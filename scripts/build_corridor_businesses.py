"""Match HCAD business accounts to the corridor parcels for one year.

HCAD's business personal property file (t_business_acct.txt) has a site address but no parcel
account number, so businesses are matched to parcels by address:
  1. exact: same street number and street name as a parcel's situs address.
  2. approximate: otherwise, the parcel with the nearest street number on the same street,
     in the same hundred block and on the same side (odd/even), within MAX_NUMBER_GAP.
     This catches tenants with their own suite number in a strip center.
Matching runs against every parcel near the corridor, so a business next door to a corridor
block is not pulled into it. Only businesses that land on a corridor parcel are kept.

Run after build_corridor_parcels.py, from the repo root:
    .venv/bin/python scripts/build_corridor_businesses.py --year 2024
"""

import argparse
import json
import re
import shutil
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyogrio

ROOT = Path(__file__).resolve().parents[1]
PARCELS = {2024: ROOT / "data/raw/hcad/hcad_parcels_2024/Parcels.shp"}
BUSINESS = {2024: ROOT / "data/raw/hcad/hcad_tables_2024/PP_files/t_business_acct.txt"}
OUT_DIR = ROOT / "data/processed"
WEB_DATA = ROOT / "web/public/data"

MAX_NUMBER_GAP = 50

# HCAD schedule codes that describe a business operating at the site. Left out: T vehicles only,
# I leased equipment (owned by a leasing company), Y radio/cell sites, S billboards, utilities,
# pipelines, aircraft, vessels and mobile homes.
KEEP_SCHEDULES = {"A", "L", "N", "Q", "V"}
SKIP_SIC = {"0002", "0002T"}  # "vehicle(s) only", "travel trailer(s) only"

STREET_FIXES = {"WESTHEMER": "WESTHEIMER", "SHEPHERD DR": "S SHEPHERD DR"}


def norm(addr):
    s = re.sub(r"\s+", " ", str(addr or "").upper()).strip()
    for bad, good in STREET_FIXES.items():
        s = re.sub(rf"(?<![A-Z]){bad}\b", good, s)
    return s.replace("S S SHEPHERD", "S SHEPHERD")


def split_addr(a):
    m = re.match(r"^(\d+)\s+(.+)$", a)
    return (int(m.group(1)), m.group(2)) if m else (None, a)


def build(year):
    corridor = gpd.read_file(OUT_DIR / f"westheimer-parcels-{year}.geojson")
    corridor_ids = set(corridor["id"])

    # Every parcel in the area, so near-miss addresses can match a non-corridor neighbor.
    bbox = tuple(corridor.to_crs(2278).total_bounds + [-1500, -1500, 1500, 1500])
    area = pyogrio.read_dataframe(PARCELS[year], bbox=bbox, read_geometry=False, columns=["HCAD_NUM", "LocAddr"])
    area["a"] = area["LocAddr"].map(norm)
    area[["num", "street"]] = area["a"].apply(lambda a: pd.Series(split_addr(a)))
    area = area[area["num"].notna() & (area["num"] > 0)]
    exact = dict(zip(area["a"], area["HCAD_NUM"]))  # several accounts can share an address; any is fine for the parcel
    by_street = {k: g[["num", "HCAD_NUM"]].values for k, g in area.groupby("street")}

    b = pd.read_csv(BUSINESS[year], sep="\t", dtype=str, quoting=3, encoding="latin-1")
    b = b.apply(lambda c: c.str.strip())  # HCAD pads account numbers and codes with spaces
    b = b[b["sched_cd"].isin(KEEP_SCHEDULES) & ~b["sic"].isin(SKIP_SIC)].copy()
    b["a"] = b["site_addr"].map(norm)
    b[["num", "street"]] = b["a"].apply(lambda a: pd.Series(split_addr(a)))
    b = b[b["street"].isin(by_street) & b["num"].notna()]

    def match(row):
        if row.a in exact:
            return exact[row.a], "exact"
        n = int(row.num)
        best, gap = None, MAX_NUMBER_GAP + 1
        for num, acct in by_street[row.street]:
            num = int(num)
            if num // 100 == n // 100 and num % 2 == n % 2 and abs(num - n) < gap:
                best, gap = acct, abs(num - n)
        return (best, "approximate") if best else (None, None)

    b[["parcel_id", "match"]] = b.apply(lambda r: pd.Series(match(r)), axis=1)
    b = b[b["parcel_id"].isin(corridor_ids)].copy()

    def title(s):
        return s if not isinstance(s, str) else s.strip()

    # Public fields only: no phone numbers, mailing addresses or legal owner names
    # (sole proprietors are often people).
    out = {}
    for pid, g in b.sort_values(["parcel_id", "name"]).groupby("parcel_id"):
        out[pid] = [
            {
                "account": r.acct,
                "name": title(r["name"]),
                "address": r.a,
                "sic": r.sic,
                "sic_description": title(r.sic_dscr),
                "sqft": int(r.sqft) if str(r.sqft).isdigit() else None,
                "match": r.match,
            }
            for _, r in g.iterrows()
        ]

    n_exact = (b["match"] == "exact").sum()
    print(f"Businesses on corridor parcels: {len(b):,} ({n_exact} exact, {len(b) - n_exact} approximate)")
    print(f"Parcels with at least one business: {len(out):,} of {len(corridor_ids):,}")
    print(b.merge(corridor[["id", "segment"]], left_on="parcel_id", right_on="id").groupby("segment").size().to_string())

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"westheimer-businesses-{year}.json"
    path.write_text(json.dumps(out, indent=1))
    shutil.copy(path, WEB_DATA / path.name)
    print(f"Wrote {path.relative_to(ROOT)} ({path.stat().st_size / 1e3:.0f} KB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024, choices=sorted(BUSINESS))
    build(ap.parse_args().year)
