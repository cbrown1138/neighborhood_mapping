"""Match HCAD business accounts to the Lower Westheimer corridor parcels for one year.

HCAD's business personal property file (t_business_acct.txt) has a business name, SIC code and
square footage, but no real-property account number. So businesses are matched to parcels by
site address:

  1. Address keys. Parcel site addresses come from real_acct.txt (site_addr_1), falling back to
     the parcel shapefile. Both sides are reduced to house number + street name, dropping
     direction, street suffix and unit ("120 W WESTHEIMER RD STE K" -> "120 WESTHEIMER").
     Because direction is dropped, the business's ZIP must be one that the street has near the
     corridor (N Shepherd Dr is 77008, the corridor's S Shepherd Dr is 77098/77019). The ZIP is
     not part of the key itself: Westheimer is the 77019/77098 line, and the parcel file and the
     business file often put the same address in different ZIPs.
  2. Exact: the business key equals a parcel key. When several parcels share a key (condos,
     split lots), the business goes to a commercial (F) parcel if there is one, else the lowest
     account number, and is flagged ambiguous.
  3. Approximate: otherwise, the parcel with the nearest house number on the same street, in
     the same hundred block and on the same side (odd/even), within MAX_NUMBER_GAP. This catches
     tenants with their own number in a strip center ("1624 WESTHEIMER" -> parcel "1618").
  Matching runs against every parcel near the corridor, so a business next door to a corridor
  block is not pulled into it. Only businesses that land on a corridor parcel are kept.

Accounts that aren't a business operating at the site are left out: vehicle-only accounts,
home businesses, leased equipment (owned by a leasing company), cell/radio sites, billboards,
utilities and pipelines.

Inputs (run scripts/build_corridor_parcels.py first):
    data/processed/westheimer-parcels-<year>.geojson
    data/raw/hcad/hcad_parcels_<year>/Parcels.shp
    data/raw/hcad/hcad_tables_<year>/Real_acct_owner/real_acct.txt
    data/raw/hcad/hcad_tables_<year>/PP_files/t_business_acct.txt

Outputs:
    data/processed/westheimer-businesses-<year>.json  (also copied to web/public/data/)
        { parcel id: [business, ...] } for the map popup. Trade names only: no legal owner
        names (often private people), phone numbers or mailing addresses.
    data/interim/corridor-businesses-<year>.csv  (git-ignored)
        one row per matched business, including the legal owner name, for research.
    data/interim/corridor-unmatched-commercial-<year>.csv  (git-ignored)
        commercial (F) parcels with no business matched.

Run from the repo root:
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
PROCESSED = ROOT / "data/processed"
INTERIM = ROOT / "data/interim"
WEB_DATA = ROOT / "web/public/data"

MAX_NUMBER_GAP = 50

# HCAD schedule codes for a business operating at the site (A business personal property,
# L light manufacturing, N stored products, Q dealer inventory, V general industrial).
# Left out: T vehicles, I leased equipment, Y radio/cell, S billboards, utilities, pipelines,
# aircraft, vessels, mobile homes.
KEEP_SCHEDULES = {"A", "L", "N", "Q", "V"}
# SIC descriptions that aren't a business operating at the address.
NOT_STOREFRONTS = {"VEHICLE(S) ONLY", "TRAVEL TRAILER(S) ONLY", "BUSINESS IN RESIDENCE"}

SUFFIXES = "STREET|ST|ROAD|RD|AVENUE|AVE|BOULEVARD|BLVD|DRIVE|DR|LANE|LN|COURT|CT|PLACE|PL|WAY|PKWY"
ADDR = re.compile(r"^(\d+)\s+(?:[NSEW]\s+)?(.+?)(?:\s+(?:" + SUFFIXES + r")\b.*)?$")
# A trailing unit written without a suffix before it: "216 WESTHEIMER 2", "120 WESTHEIMER K".
UNIT_TOKEN = re.compile(r"[A-Z]?\d+[A-Z]?|[A-Z]|STE|SUITE|UNIT|APT|BLDG|#\S*")
STREET_FIXES = {"WESTHEMER": "WESTHEIMER"}


def address_key(addr):
    """(house number, street name), or (None, None) for unaddressed (number 0) or unparseable."""
    a = re.sub(r"\s+", " ", str(addr or "").upper()).strip()
    m = ADDR.match(a)
    if not m or int(m.group(1)) == 0:
        return None, None
    name = m.group(2).split(" ")
    while len(name) > 1 and UNIT_TOKEN.fullmatch(name[-1]):
        name.pop()
    street = " ".join(name)
    return int(m.group(1)), STREET_FIXES.get(street, street)


def read_hcad(path, **kw):
    """HCAD text files: tab-delimited, header row, Latin-1, no quoting, padded with spaces."""
    df = pd.read_csv(path, sep="\t", dtype=str, encoding="latin-1", quoting=3, on_bad_lines="skip", **kw)
    return df.apply(lambda c: c.str.strip())


def add_keys(df, col):
    keys = df[col].map(address_key)
    df["num"] = keys.str[0]
    df["street"] = keys.str[1]
    return df


def build(year):
    tables = ROOT / f"data/raw/hcad/hcad_tables_{year}"
    corridor = gpd.read_file(PROCESSED / f"westheimer-parcels-{year}.geojson")
    corridor_ids = set(corridor["id"])

    # Every parcel near the corridor, so near-miss addresses can match a non-corridor neighbor.
    bbox = tuple(corridor.to_crs(2278).total_bounds + [-1500, -1500, 1500, 1500])
    area = pyogrio.read_dataframe(
        ROOT / f"data/raw/hcad/hcad_parcels_{year}/Parcels.shp",
        bbox=bbox, read_geometry=False, columns=["HCAD_NUM", "LocAddr", "zip"],
    ).rename(columns={"HCAD_NUM": "id"})
    area["zip5"] = area["zip"].fillna("").str.strip().str[:5]
    real = read_hcad(tables / "Real_acct_owner/real_acct.txt", usecols=["acct", "site_addr_1", "site_addr_3", "state_class"])
    real["site_zip5"] = real.pop("site_addr_3").fillna("").str[:5]
    area = area.merge(real, left_on="id", right_on="acct", how="left").drop(columns="acct")
    area["state_class"] = area["state_class"].fillna("")
    area["site_zip5"] = area["site_zip5"].fillna("")
    area["site"] = area["site_addr_1"].where(area["site_addr_1"].fillna("") != "", area["LocAddr"])
    area = add_keys(area, "site")
    area["in_corridor"] = area["id"].isin(corridor_ids)
    keyed = area[area["num"].notna()].copy()
    # ZIPs each street has near the corridor, from both the parcel shapefile and real_acct.txt.
    street_zips = (
        pd.concat([keyed[["street", "zip5"]], keyed[["street", "site_zip5"]].rename(columns={"site_zip5": "zip5"})])
        .query("zip5 != ''").groupby("street")["zip5"].agg(set).to_dict()
    )
    keyed["key"] = keyed["num"].astype(int).astype(str) + " " + keyed["street"]

    # Exact lookup: one parcel per key, preferring commercial (F), then lowest account number.
    keyed["rank"] = (~keyed["state_class"].str.startswith("F")).astype(int)
    keyed = keyed.sort_values(["key", "rank", "id"])
    shared = keyed.groupby("key")["id"].transform("size")
    exact = keyed.assign(shared=shared).drop_duplicates("key").set_index("key")[["id", "shared"]]
    by_street = {s: g[["num", "id"]].values for s, g in keyed.groupby("street")}

    biz = read_hcad(tables / "PP_files/t_business_acct.txt")
    biz = biz[biz["tax_year"] == str(year)]
    biz = add_keys(biz.copy(), "site_addr")
    biz_zip = biz["site_zip"].fillna("").str[:5]
    near = [z in street_zips.get(st, ()) for st, z in zip(biz["street"], biz_zip)]
    biz = biz[near].copy()
    print(f"HCAD business accounts on corridor-area streets: {len(biz):,}")
    biz["key"] = biz["num"].astype(int).astype(str) + " " + biz["street"]

    def match(row):
        if row.key in exact.index:
            hit = exact.loc[row.key]
            return hit["id"], "exact", bool(hit["shared"] > 1)
        n = int(row.num)
        best, gap = None, MAX_NUMBER_GAP + 1
        for num, pid in by_street[row.street]:
            num = int(num)
            if num // 100 == n // 100 and num % 2 == n % 2 and abs(num - n) < gap:
                best, gap = pid, abs(num - n)
        return (best, "approximate", False) if best else (None, None, False)

    biz[["parcel_id", "match", "ambiguous"]] = biz.apply(lambda r: pd.Series(match(r)), axis=1)
    on_corridor = biz[biz["parcel_id"].isin(corridor_ids)].copy()

    not_site = ~on_corridor["sched_cd"].isin(KEEP_SCHEDULES) | on_corridor["sic_dscr"].isin(NOT_STOREFRONTS)
    print(f"  on corridor parcels: {len(on_corridor):,}; left out as not a business at the site: {not_site.sum()}")
    print("   ", on_corridor[not_site].groupby(["sched_cd", "sic_dscr"]).size().sort_values(ascending=False).head(8).to_dict())
    b = on_corridor[~not_site].copy()
    b["sqft"] = pd.to_numeric(b["sqft"], errors="coerce")
    b = b.merge(corridor[["id", "segment", "block_id"]], left_on="parcel_id", right_on="id").drop(columns="id")
    b = b.sort_values(["segment", "parcel_id", "name"])

    n_exact = (b["match"] == "exact").sum()
    print(f"Businesses kept: {len(b):,} on {b['parcel_id'].nunique()} parcels "
          f"({n_exact} exact, {len(b) - n_exact} approximate, {b['ambiguous'].sum()} at shared addresses)")
    print(b.groupby("segment").size().to_string())

    # Map data: public fields only.
    web = {
        pid: [
            {
                "account": r["acct"],
                "name": r["name"],
                "address": r["site_addr"],
                "sic": r["sic"],
                "sic_description": r["sic_dscr"],
                "sqft": int(r["sqft"]) if pd.notna(r["sqft"]) and r["sqft"] > 0 else None,
                "match": r["match"],
            }
            for _, r in g.iterrows()
        ]
        for pid, g in b.groupby("parcel_id", sort=False)
    }
    path = PROCESSED / f"westheimer-businesses-{year}.json"
    path.write_text(json.dumps(web, indent=1))
    shutil.copy(path, WEB_DATA / path.name)
    print(f"Wrote {path.relative_to(ROOT)} ({path.stat().st_size / 1e3:.0f} KB)")

    # Research tables (git-ignored).
    corridor_area = area[area["in_corridor"]]
    commercial = corridor_area[corridor_area["state_class"].str.startswith("F")]
    unmatched = commercial[~commercial["id"].isin(b["parcel_id"])]
    unmatched = unmatched.merge(corridor[["id", "segment", "block_id"]], on="id")
    print(f"Commercial (F) parcels with a business: {commercial['id'].isin(b['parcel_id']).sum()}/{len(commercial)}")
    research = b.rename(columns={"acct": "business_acct", "name": "trade_name", "bus_name": "legal_name"})
    research["assessed_value"] = pd.to_numeric(research["asd_val"], errors="coerce")
    research["year"] = year
    INTERIM.mkdir(parents=True, exist_ok=True)
    for name, df in {
        f"corridor-businesses-{year}.csv": research[[
            "business_acct", "trade_name", "legal_name", "site_addr", "sched_cd", "sic", "sic_dscr",
            "sqft", "class_code_dscr", "assessed_value", "parcel_id", "segment", "block_id",
            "match", "ambiguous", "year",
        ]],
        f"corridor-unmatched-commercial-{year}.csv": unmatched[["id", "site", "state_class", "segment", "block_id"]]
        .rename(columns={"site": "site_addr"}).sort_values(["segment", "id"]),
    }.items():
        df.to_csv(INTERIM / name, index=False)
        print(f"Wrote {(INTERIM / name).relative_to(ROOT)} ({len(df):,} rows)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024)
    build(ap.parse_args().year)
