"""Match HCAD business accounts to Lower Westheimer corridor parcels for one year.

HCAD's business personal property file (t_business_acct.txt) has a business name, SIC code
and square footage, but no real-property account number. So businesses are matched to
parcels by site address:
  1. Each corridor parcel's site address comes from real_acct.txt (site_addr_1).
  2. Both addresses are reduced to house number + street name, dropping direction, street
     suffix and unit ("120 W WESTHEIMER RD STE K" -> "120 WESTHEIMER").
  3. A business matches a parcel when the keys are equal. When several corridor parcels
     share a key (condos, split lots), the business goes to a commercial (F) parcel if there
     is one, else the first by account number, and is flagged as ambiguous.

Vehicle-only accounts and home businesses are left out: they aren't storefronts.

Inputs (run scripts/build_corridor_parcels.py first):
    data/processed/westheimer-parcels-<year>.geojson
    data/raw/hcad/hcad_tables_<year>/Real_acct_owner/real_acct.txt
    data/raw/hcad/hcad_tables_<year>/PP_files/t_business_acct.txt

Outputs (git-ignored; business names can be people's names):
    data/interim/corridor-businesses-<year>.csv           one row per matched business
    data/interim/corridor-unmatched-commercial-<year>.csv commercial parcels with no business

Run from the repo root:
    .venv/bin/python scripts/match_businesses.py --year 2024
"""

import argparse
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data/processed"
INTERIM = ROOT / "data/interim"

# SIC descriptions that aren't a business operating at the address.
NOT_STOREFRONTS = {"VEHICLE(S) ONLY", "BUSINESS IN RESIDENCE"}

SUFFIXES = "STREET|ST|ROAD|RD|AVENUE|AVE|BOULEVARD|BLVD|DRIVE|DR|LANE|LN|COURT|CT|PLACE|PL|WAY|PKWY"
ADDR = re.compile(r"^(\d+)\s+(?:[NSEW]\s+)?(.+?)(?:\s+(?:" + SUFFIXES + r")\b.*)?$")
# A trailing unit written without a suffix before it: "216 WESTHEIMER 2", "120 WESTHEIMER K".
UNIT_TOKEN = re.compile(r"[A-Z]?\d+[A-Z]?|[A-Z]|STE|SUITE|UNIT|APT|BLDG|#\S*")


def address_key(addr):
    """House number + street name, or None for unaddressed (house number 0) or unparseable."""
    a = re.sub(r"\s+", " ", str(addr).upper()).strip()
    m = ADDR.match(a)
    if not m or m.group(1) == "0":
        return None
    name = m.group(2).split(" ")
    while len(name) > 1 and UNIT_TOKEN.fullmatch(name[-1]):
        name.pop()
    return f"{int(m.group(1))} {' '.join(name)}"


def read_hcad(path, **kw):
    """HCAD text files: tab-delimited, header row, Latin-1, no quoting."""
    return pd.read_csv(path, sep="\t", dtype=str, encoding="latin-1", quoting=3,
                       on_bad_lines="skip", **kw)


def load_parcels(year):
    path = PROCESSED / f"westheimer-parcels-{year}.geojson"
    props = [f["properties"] for f in json.loads(path.read_text())["features"]]
    return pd.DataFrame(props)[["id", "address", "segment", "block_id", "stacked"]]


def match(year):
    tables = ROOT / f"data/raw/hcad/hcad_tables_{year}"
    parcels = load_parcels(year)
    print(f"Corridor parcels: {len(parcels):,}")

    real = read_hcad(tables / "Real_acct_owner/real_acct.txt",
                     usecols=["acct", "site_addr_1", "state_class"])
    real["acct"] = real.acct.str.strip()
    parcels = parcels.merge(real, left_on="id", right_on="acct", how="left").drop(columns="acct")
    missing = parcels.site_addr_1.isna().sum()
    if missing:
        print(f"  {missing} corridor parcels have no real_acct row")
    parcels["state_class"] = parcels.state_class.fillna("").str.strip()
    parcels["key"] = parcels.site_addr_1.map(address_key)

    # One parcel per address key: prefer commercial (F) parcels, then lowest account number.
    keyed = parcels[parcels.key.notna()].copy()
    keyed["rank"] = (~keyed.state_class.str.startswith("F")).astype(int)
    keyed = keyed.sort_values(["key", "rank", "id"])
    shared = keyed.groupby("key").id.transform("size")
    by_key = keyed.assign(parcels_at_address=shared).drop_duplicates("key")

    biz = read_hcad(tables / "PP_files/t_business_acct.txt")
    biz = biz[biz.tax_year.str.strip() == str(year)].copy()
    for col in ["acct", "bus_name", "site_addr", "sic", "sic_dscr", "class_code_dscr"]:
        biz[col] = biz[col].fillna("").str.strip()
    print(f"HCAD business accounts in {year}: {len(biz):,}")
    biz["key"] = biz.site_addr.map(address_key)
    biz = biz[biz.key.isin(set(by_key.key))]
    dropped = biz.sic_dscr.isin(NOT_STOREFRONTS)
    print(f"  at corridor addresses: {len(biz):,} ({dropped.sum()} vehicle-only or home businesses left out)")
    biz = biz[~dropped]

    out = biz.merge(by_key[["key", "id", "segment", "block_id", "state_class", "parcels_at_address"]], on="key")
    out = out.rename(columns={"acct": "business_acct", "id": "parcel_id", "state_class": "parcel_state_class"})
    out["sqft"] = pd.to_numeric(out.sqft, errors="coerce").fillna(0).astype(int)
    out["assessed_value"] = pd.to_numeric(out.asd_val, errors="coerce")
    out["ambiguous"] = out.parcels_at_address > 1
    out["year"] = year
    out = out[[
        "business_acct", "bus_name", "site_addr", "sic", "sic_dscr", "sqft", "class_code_dscr",
        "assessed_value", "parcel_id", "segment", "block_id", "parcel_state_class", "ambiguous", "year",
    ]].sort_values(["segment", "parcel_id", "bus_name"])

    commercial = parcels[parcels.state_class.str.startswith("F")]
    unmatched = commercial[~commercial.id.isin(out.parcel_id)]
    unmatched = unmatched[["id", "site_addr_1", "state_class", "segment", "block_id"]].sort_values(["segment", "id"])

    print(f"Businesses matched: {len(out):,} on {out.parcel_id.nunique()} parcels "
          f"({out.ambiguous.sum()} at addresses shared by several parcels)")
    print(f"  with square footage: {(out.sqft > 0).sum()}")
    print(f"Commercial (F) parcels with a business: {commercial.id.isin(out.parcel_id).sum()}/{len(commercial)}")
    print("Businesses by segment:")
    print(out.groupby("segment").size().to_string())

    INTERIM.mkdir(parents=True, exist_ok=True)
    for name, df in {
        f"corridor-businesses-{year}.csv": out,
        f"corridor-unmatched-commercial-{year}.csv": unmatched,
    }.items():
        path = INTERIM / name
        df.to_csv(path, index=False)
        print(f"Wrote {path.relative_to(ROOT)} ({len(df):,} rows)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024)
    match(ap.parse_args().year)
