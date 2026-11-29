"""Grade each corridor parcel from -1 to +1.

Rules, in order (the first that applies sets the parcel's score and `basis`):

  override      data/reference/parcel-overrides.csv (e.g. Houston Community College's campus).
  businesses    Each business gets a ranking from data/reference/crosswalk.csv (by SIC code),
                with exceptions in data/reference/business-overrides.csv: +1 positive,
                0 neutral, -1 negative, blank = left out. The score is the floor-area-weighted
                mean: sum(ranking * sqft) / sum(sqft). A business with no square footage on
                file is weighted by the median of all ranked corridor businesses.
  residential   HCAD state class A, B, O or Z (homes, apartments, condos, builder lots): 0.
  gas station   A convenience-market building on a parcel with fuel tanks or service-station
                paving: -1.
  building      Commercial buildings with no business on file, ranked by HCAD building type
                (data/reference/building-types.csv), weighted by each building's floor area.
  parking       No building, and paving covers at least half the land: surface parking, -1.
  public strip  No building, owned by the City of Houston or Harris County (right-of-way left
                from street widening): 0.
  vacant        Any other land with no building: -1.
  (unranked)    No HCAD account record at all.

Paved ground: for parcels graded on businesses or buildings, the score is blended with -1 by the
share of the land that is paved (HCAD paving extra features, capped at the land area):
    score = (1 - w*s) * use_score + w*s * (-1),   s = paved_share, w = PAVING_WEIGHT
so a shop with half its lot paved scores lower than one built out to the sidewalk. Paving is
treated as car space (parking, drive aisles, loading) without telling them apart. Overrides,
residential parcels, gas stations and land with no building aren't blended.

ranking = "positive" if score > 0, "negative" if score < 0, "neutral" if score == 0.

Run after build_corridor_parcels.py and build_corridor_businesses.py, from the repo root:
    .venv/bin/python scripts/rank_corridor_parcels.py --year 2024
It rewrites, in data/processed/ and web/public/data/:
    westheimer-parcels-<year>.geojson      adds score, ranking, basis, category, state_class,
                                           paved_sqft, paved_share, and use_score (before the
                                           paving blend) where the blend applied
    westheimer-businesses-<year>.json      adds category and ranking to each business
The script stops if a SIC code or building type on the corridor is missing from the reference
files, so every grade traces back to a written rule.
"""

import argparse
import json
import shutil
from collections import Counter
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data/processed"
WEB_DATA = ROOT / "web/public/data"
REFERENCE = ROOT / "data/reference"

RESIDENTIAL_CLASSES = ("A", "B", "O", "Z")
PUBLIC_OWNERS = ("CITY OF HOUSTON", "COUNTY OF HARRIS", "HARRIS COUNTY")
PAVING_CODES = ("CPA", "CPC", "CSG")  # asphalt, concrete, stabilized gravel paving
PARKING_SHARE = 0.5
PAVING_WEIGHT = 0.5  # how strongly paved share pulls a business or building parcel toward -1
BLENDED_BASES = ("businesses", "building")
CONVENIENCE_MARKET = "8419"


def to_rank(s):
    return int(s) if str(s).strip() else None


def read_ref(name, key):
    df = pd.read_csv(REFERENCE / name, dtype=str).fillna("")
    return {r[key]: (r["category"], to_rank(r["ranking"])) for _, r in df.iterrows()}


def read_hcad(path, ids, **kw):
    df = pd.read_csv(path, sep="\t", dtype=str, encoding="latin-1", quoting=3, on_bad_lines="skip", **kw)
    df = df.apply(lambda c: c.str.strip())
    return df[df["acct"].isin(ids)]


def weighted(items):
    """items: [(ranking, weight)] -> weighted mean."""
    return sum(r * w for r, w in items) / sum(w for _, w in items)


def build(year):
    by_sic = read_ref("crosswalk.csv", "sic")
    by_acct = read_ref("business-overrides.csv", "account")
    by_parcel = read_ref("parcel-overrides.csv", "parcel_id")
    by_bldg = read_ref("building-types.csv", "impr_mdl_cd")

    parcels_path = PROCESSED / f"westheimer-parcels-{year}.geojson"
    biz_path = PROCESSED / f"westheimer-businesses-{year}.json"
    parcels = json.loads(parcels_path.read_text())
    businesses = json.loads(biz_path.read_text())
    ids = {f["properties"]["id"] for f in parcels["features"]}

    unmapped = sorted({b["sic"] for v in businesses.values() for b in v} - set(by_sic))
    if unmapped:
        raise SystemExit(f"SIC codes missing from crosswalk.csv: {unmapped}. Add a row for each, then rerun.")
    for v in businesses.values():
        for b in v:
            b["category"], b["ranking"] = by_acct.get(b["account"], by_sic[b["sic"]])
    ranked = [b for v in businesses.values() for b in v if b["ranking"] is not None]
    median_sqft = int(pd.Series([b["sqft"] for b in ranked if b["sqft"]]).median())

    # HCAD property tables for the corridor parcels.
    tables = ROOT / f"data/raw/hcad/hcad_tables_{year}"
    real = read_hcad(tables / "Real_acct_owner/real_acct.txt", ids,
                     usecols=["acct", "state_class", "mailto", "land_ar"]).set_index("acct")
    bldgs = read_hcad(tables / "Real_building_land/building_other.txt", ids,
                      usecols=["acct", "impr_mdl_cd", "im_sq_ft"])
    bldgs["sqft"] = pd.to_numeric(bldgs["im_sq_ft"], errors="coerce").fillna(0)
    feats = read_hcad(tables / "Real_building_land/extra_features.txt", ids,
                      usecols=["acct", "cd", "l_dscr", "uts"])
    feats["uts"] = pd.to_numeric(feats["uts"], errors="coerce").fillna(0)
    paving = feats[feats["cd"].str.startswith(PAVING_CODES)].groupby("acct")["uts"].sum()
    fuel = set(feats[feats["l_dscr"].str.contains("Petroleum|Service Stat", na=False)]["acct"])

    missing_types = set()  # building types needed for a grade but not in building-types.csv

    def grade(p):
        """-> (score, basis, category) or None."""
        pid = p["id"]
        if pid in by_parcel:
            cat, rank = by_parcel[pid]
            return rank, "override", cat
        rows = [b for b in businesses.get(pid, []) if b["ranking"] is not None]
        if rows:
            return weighted([(b["ranking"], b["sqft"] or median_sqft) for b in rows]), "businesses", None
        if pid not in real.index:
            return None
        acct = real.loc[pid]
        if acct["state_class"].startswith(RESIDENTIAL_CLASSES):
            return 0, "residential", "Residential"
        b = bldgs[bldgs["acct"] == pid]
        if len(b):
            missing_types.update(set(b["impr_mdl_cd"]) - set(by_bldg))
            if missing_types:
                return None
            if CONVENIENCE_MARKET in set(b["impr_mdl_cd"]) and pid in fuel:
                return -1, "gas station", "Gas station"
            items = [(by_bldg[c][1], s or 1) for c, s in zip(b["impr_mdl_cd"], b["sqft"]) if by_bldg[c][1] is not None]
            cats = sorted({by_bldg[c][0] for c in b["impr_mdl_cd"]})
            if items:
                return weighted(items), "building", " / ".join(cats)
        land = pd.to_numeric(acct["land_ar"], errors="coerce") or 0
        if land and paving.get(pid, 0) >= PARKING_SHARE * land:
            return -1, "parking", "Surface parking"
        if acct["mailto"].startswith(PUBLIC_OWNERS):
            return 0, "public strip", "City or county strip"
        return -1, "vacant", "Vacant land"

    land_ar = pd.to_numeric(real["land_ar"], errors="coerce")

    def paved_share(pid):
        land, paved = land_ar.get(pid), paving.get(pid, 0)
        return min(paved / land, 1.0) if paved and land and land > 0 else 0.0

    tally, bases = Counter(), Counter()
    blended = []
    for f in parcels["features"]:
        p = f["properties"]
        for k in ("score", "ranking", "basis", "category", "paved_sqft", "paved_share", "use_score"):
            p.pop(k, None)
        p["state_class"] = real["state_class"].get(p["id"], "")
        if paving.get(p["id"]):
            p["paved_sqft"] = int(paving[p["id"]])
            p["paved_share"] = round(paved_share(p["id"]), 3)
        g = grade(p)
        if g:
            score, p["basis"], cat = g
            s = PAVING_WEIGHT * paved_share(p["id"])
            if p["basis"] in BLENDED_BASES and s:
                p["use_score"] = round(score, 3)
                score = (1 - s) * score - s
                blended.append(p["use_score"] - score)
            p["score"] = round(score, 3)
            p["ranking"] = "positive" if score > 0 else "negative" if score < 0 else "neutral"
            if cat:
                p["category"] = cat
            bases[(p["basis"], p["ranking"])] += 1
        tally[p.get("ranking", "unranked")] += 1
    if missing_types:
        raise SystemExit(f"Building types missing from building-types.csv: {sorted(missing_types)}. "
                         "Add a row for each, then rerun.")

    print(f"Ranked businesses: {len(ranked)} (median sqft {median_sqft:,} used for "
          f"{sum(1 for b in ranked if not b['sqft'])} with none on file)")
    print(f"Parcels: {dict(tally)}")
    if blended:
        print(f"Paving blend: {len(blended)} parcels lowered, median drop "
              f"{pd.Series(blended).median():.2f}")
    print(f"Paved land: {int(paving.sum()):,} of {int(land_ar.sum()):,} sq ft "
          f"({paving.sum() / land_ar.sum():.0%})")
    for (basis, ranking), n in sorted(bases.items()):
        print(f"  {basis:<13} {ranking:<9} {n}")

    for path, data in [(parcels_path, parcels), (biz_path, businesses)]:
        path.write_text(json.dumps(data, indent=1 if path.suffix == ".json" else None))
        shutil.copy(path, WEB_DATA / path.name)
        print(f"Wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024)
    build(ap.parse_args().year)
