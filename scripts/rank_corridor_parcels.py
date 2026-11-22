"""Grade each corridor parcel from the businesses on it.

Each business gets a ranking from data/reference/crosswalk.csv (by SIC code), with per-business
exceptions in data/reference/business-overrides.csv:
    +1 positive, 0 neutral (offices, trades), -1 negative, blank = left out.
A parcel's score is the floor-area-weighted mean of its businesses' rankings:
    score = sum(ranking * sqft) / sum(sqft)        (from -1 to +1)
A business with no square footage on file is weighted by the median square footage of all
ranked corridor businesses, so it still counts.

Parcels with no ranked business:
    residential (HCAD state class A, B, O, Z) -> score 0, "neutral" (README: residential is neutral)
    anything else (vacant land, commercial with no business found, exempt) -> unranked

ranking = "positive" if score > 0, "negative" if score < 0, "neutral" if score == 0.

Run after build_corridor_parcels.py and build_corridor_businesses.py, from the repo root:
    .venv/bin/python scripts/rank_corridor_parcels.py --year 2024
It rewrites, in data/processed/ and web/public/data/:
    westheimer-parcels-<year>.geojson      adds score, ranking, state_class
    westheimer-businesses-<year>.json      adds category and ranking to each business
"""

import argparse
import json
import shutil
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data/processed"
WEB_DATA = ROOT / "web/public/data"
REFERENCE = ROOT / "data/reference"
RESIDENTIAL_CLASSES = ("A", "B", "O", "Z")


def load_rules():
    cw = pd.read_csv(REFERENCE / "crosswalk.csv", dtype=str).fillna("")
    ov = pd.read_csv(REFERENCE / "business-overrides.csv", dtype=str).fillna("")
    to_rank = lambda s: int(s) if s.strip() else None
    by_sic = {r.sic: (r.category, to_rank(r.ranking)) for r in cw.itertuples()}
    by_acct = {r.account: (r.category, to_rank(r.ranking)) for r in ov.itertuples()}
    return by_sic, by_acct


def build(year):
    by_sic, by_acct = load_rules()
    parcels_path = PROCESSED / f"westheimer-parcels-{year}.geojson"
    biz_path = PROCESSED / f"westheimer-businesses-{year}.json"
    parcels = json.loads(parcels_path.read_text())
    businesses = json.loads(biz_path.read_text())

    unmapped = sorted({b["sic"] for v in businesses.values() for b in v} - set(by_sic))
    if unmapped:
        raise SystemExit(f"SIC codes missing from crosswalk.csv: {unmapped}. Add a row for each, then rerun.")

    for v in businesses.values():
        for b in v:
            b["category"], b["ranking"] = by_acct.get(b["account"], by_sic[b["sic"]])
    ranked = [b for v in businesses.values() for b in v if b["ranking"] is not None]
    median_sqft = int(pd.Series([b["sqft"] for b in ranked if b["sqft"]]).median())

    real = pd.read_csv(
        ROOT / f"data/raw/hcad/hcad_tables_{year}/Real_acct_owner/real_acct.txt",
        sep="\t", dtype=str, encoding="latin-1", quoting=3, on_bad_lines="skip",
        usecols=["acct", "state_class"],
    ).apply(lambda c: c.str.strip())
    state_class = dict(zip(real["acct"], real["state_class"]))

    tally = {"positive": 0, "neutral": 0, "negative": 0, "unranked": 0}
    for f in parcels["features"]:
        p = f["properties"]
        p.pop("score", None)
        p.pop("ranking", None)
        p["state_class"] = state_class.get(p["id"], "")
        rows = [b for b in businesses.get(p["id"], []) if b["ranking"] is not None]
        if rows:
            weights = [b["sqft"] or median_sqft for b in rows]
            score = sum(b["ranking"] * w for b, w in zip(rows, weights)) / sum(weights)
            p["score"] = round(score, 3)
        elif p["state_class"].startswith(RESIDENTIAL_CLASSES):
            p["score"] = 0
        if "score" in p:
            p["ranking"] = "positive" if p["score"] > 0 else "negative" if p["score"] < 0 else "neutral"
        tally[p.get("ranking", "unranked")] += 1

    n_business = sum(1 for f in parcels["features"] if businesses.get(f["properties"]["id"]))
    print(f"Ranked businesses: {len(ranked)} (median sqft {median_sqft:,} used for "
          f"{sum(1 for b in ranked if not b['sqft'])} with none on file)")
    print(f"Parcels: {tally}  ({n_business} with businesses)")
    unranked = pd.Series([f["properties"]["state_class"] for f in parcels["features"] if "ranking" not in f["properties"]])
    print("Unranked parcels by state class:", unranked.value_counts().to_dict())

    for path, data in [(parcels_path, parcels), (biz_path, businesses)]:
        # Same formatting the earlier steps use, so diffs stay readable.
        path.write_text(json.dumps(data, indent=1 if path.suffix == ".json" else None))
        shutil.copy(path, WEB_DATA / path.name)
        print(f"Wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024)
    build(ap.parse_args().year)
