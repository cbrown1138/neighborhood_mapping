"""Build the Lower Westheimer corridor parcel layer for one HCAD year.

A parcel is included when its whole city block fronts the corridor:
  1. Corridor = Westheimer Rd (Shepherd Dr to Bagby St) + Elgin St (Bagby St to Main St),
     from OpenStreetMap centerlines.
  2. City blocks = areas enclosed by OpenStreetMap street centerlines (alleys, driveways and
     footpaths are not streets, so they don't split a block; private streets such as
     Courtlandt Place do).
  3. A block is in the corridor if at least MIN_FRONTAGE_FT of its edge runs along the corridor.
     Blocks that only touch it at a corner (across Shepherd or Main) are left out.
     Every HCAD parcel whose interior point falls in that block is kept.
  4. Each block gets a segment (1-4) from the middle of its corridor frontage.

Run from the repo root:
    .venv/bin/python scripts/build_corridor_parcels.py --year 2024
"""

import argparse
import json
import shutil
from pathlib import Path

import geopandas as gpd
import pyogrio
from shapely.geometry import LineString, box
from shapely.ops import polygonize, unary_union

ROOT = Path(__file__).resolve().parents[1]
# streets_area.json: every public/private street (no alleys or service roads) around the corridor.
# The other two add the named corridor and cross streets.
OSM_FILES = [
    ROOT / "data/raw/osm/streets_area.json",
    ROOT / "data/raw/osm/streets_corridor.json",
    ROOT / "data/raw/osm/streets_shepherd.json",
]
PARCELS = {2024: ROOT / "data/raw/hcad/hcad_parcels_2024/Parcels.shp"}
OUT_DIR = ROOT / "data/processed"
WEB_DATA = ROOT / "web/public/data"

CRS_FT = 2278  # NAD83 / Texas South Central (US feet), HCAD's native projection
MIN_FRONTAGE_FT = 40  # block edge that must run along the corridor centerline

SEGMENTS = [
    (1, "Shepherd Dr to Dunlavy St"),
    (2, "Dunlavy St to Montrose Blvd"),
    (3, "Montrose Blvd to Bagby St"),
    (4, "Bagby St to Main St (Elgin St)"),
]


def load_streets():
    """Returns (all street lines, {street name: merged geometry})."""
    rows, seen = [], set()
    for f in OSM_FILES:
        for el in json.loads(f.read_text())["elements"]:
            if el["id"] in seen:
                continue
            seen.add(el["id"])
            coords = [(p["lon"], p["lat"]) for p in el["geometry"]]
            rows.append({"name": el["tags"].get("name", ""), "geometry": LineString(coords)})
    gdf = gpd.GeoDataFrame(rows, crs=4326).to_crs(CRS_FT)
    named = {name: unary_union(g.geometry.values) for name, g in gdf.groupby("name") if name}
    return gdf, named


def crossing_x(a, b):
    """Easting of where two streets cross (the corridor runs west to east)."""
    pt = a.intersection(b)
    if pt.is_empty:
        raise ValueError("streets do not cross")
    return pt.centroid.x


def build(year):
    all_streets, streets = load_streets()
    west = streets["Westheimer Road"]
    elgin = streets["Elgin Street"]
    shepherd = next(g for n, g in streets.items() if "Shepherd" in n)

    x_shepherd = crossing_x(west, shepherd)
    x_dunlavy = crossing_x(west, streets["Dunlavy Street"])
    x_montrose = crossing_x(west, streets["Montrose Boulevard"])
    # Westheimer turns into Elgin at Bagby; use the Bagby crossing of whichever street meets it.
    x_bagby = crossing_x(unary_union([west, elgin]), streets["Bagby Street"])
    x_main = crossing_x(elgin, streets["Main Street"])
    splits = [x_shepherd, x_dunlavy, x_montrose, x_bagby, x_main]
    print("Segment break eastings (ft):", [round(x) for x in splits])

    # Corridor centerline, cut at the cross-street centerlines.
    corridor = unary_union([
        west.intersection(box(x_shepherd, -1e9, x_bagby, 1e9)),
        elgin.intersection(box(x_bagby, -1e9, x_main, 1e9)),
    ])
    # City blocks: polygons enclosed by the street network.
    noded = unary_union(all_streets.geometry.values)
    blocks = gpd.GeoDataFrame(geometry=list(polygonize(noded)), crs=CRS_FT)
    blocks["block_id"] = blocks.index

    # Frontage = length of block edge lying on the corridor centerline.
    corridor_zone = corridor.buffer(3)
    edges = blocks.boundary.intersection(corridor_zone)
    blocks["frontage_ft"] = edges.length.round()
    corridor_blocks = blocks[blocks.frontage_ft >= MIN_FRONTAGE_FT].copy()

    def segment_for(edge):
        x = edge.centroid.x
        for (seg, _), lo, hi in zip(SEGMENTS, splits[:-1], splits[1:]):
            if lo <= x < hi:
                return seg
        return None

    corridor_blocks["segment"] = edges[corridor_blocks.index].apply(segment_for)
    corridor_blocks = corridor_blocks[corridor_blocks.segment.notna()]

    # Read only parcels near the corridor.
    minx, miny, maxx, maxy = corridor_blocks.total_bounds
    parcels = pyogrio.read_dataframe(PARCELS[year], bbox=(minx - 500, miny - 500, maxx + 500, maxy + 500))
    parcels = parcels[parcels.geometry.notna() & ~parcels.geometry.is_empty].copy()
    parcels["geometry"] = parcels.geometry.make_valid()
    print(f"Parcels read near corridor: {len(parcels):,}")

    # Assign every parcel to the block its interior point falls in.
    pts = parcels.copy()
    pts["geometry"] = parcels.geometry.representative_point()
    joined = gpd.sjoin(pts, corridor_blocks[["block_id", "segment", "geometry"]], predicate="within")

    # Drop street-only polygons (e.g. the median between a divided road's two sides).
    corridor_blocks = corridor_blocks[corridor_blocks.block_id.isin(joined.block_id)].copy()
    corridor_blocks["segment"] = corridor_blocks.segment.astype(int)
    corridor_blocks["acres"] = (corridor_blocks.area / 43560).round(2)
    print(f"Corridor blocks: {len(corridor_blocks)}")
    print(corridor_blocks.groupby("segment").size().to_string())
    out = parcels.loc[joined.index].copy()
    out["block_id"] = joined["block_id"].astype(int)
    out["segment"] = joined["segment"].astype(int)

    # Keep only fields the map needs. Owner names are left out on purpose: most are private people.
    out = out.rename(columns={"HCAD_NUM": "id", "LocAddr": "address"})
    out["year"] = year
    out["stacked"] = out["Stacked"].astype(int)
    out = out[["id", "address", "segment", "block_id", "stacked", "year", "geometry"]]
    out = out.sort_values(["segment", "block_id", "address"])
    dupes = out["id"].duplicated().sum()
    print(f"Corridor parcels: {len(out):,} (duplicate ids: {dupes})")
    print(out.groupby("segment").size().to_string())

    # Corridor outline for the map: one line per segment.
    seg_lines = []
    for (seg, label), lo, hi in zip(SEGMENTS, splits[:-1], splits[1:]):
        seg_lines.append({
            "segment": seg,
            "label": label,
            "geometry": corridor.intersection(box(lo, -1e9, hi, 1e9)),
        })
    seg_gdf = gpd.GeoDataFrame(seg_lines, crs=CRS_FT)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    WEB_DATA.mkdir(parents=True, exist_ok=True)
    files = {
        f"westheimer-parcels-{year}.geojson": out,
        "westheimer-corridor.geojson": seg_gdf,
        # Blocks come from the street network, not HCAD, so they don't change by year.
        "westheimer-blocks.geojson": corridor_blocks[["block_id", "segment", "acres", "frontage_ft", "geometry"]],
    }
    for name, gdf in files.items():
        path = OUT_DIR / name
        gdf.to_crs(4326).to_file(path, driver="GeoJSON", COORDINATE_PRECISION=6)
        shutil.copy(path, WEB_DATA / name)
        print(f"Wrote {path.relative_to(ROOT)} ({path.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024, choices=sorted(PARCELS))
    build(ap.parse_args().year)
