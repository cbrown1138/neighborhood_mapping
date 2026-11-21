# Data Sources

One row per downloaded file or dataset. Raw files live in `data/raw/` and are not committed to git, so this log is how anyone can get them again. See [docs/data-requirements.md](../docs/data-requirements.md) for what each source is used for.

## Folder layout

```
data/
├── raw/          # Original downloads, unchanged (git-ignored)
│   └── hcad/     # HCAD tables and parcel shapefiles, one subfolder per dataset and year
├── interim/      # Cleaned and joined tables (git-ignored)
├── processed/    # Final outputs used by the web map
└── reference/    # Crosswalk and other hand-built lookups (committed)
```

Name folders under `raw/hcad/` by source, dataset and year: `hcad_parcels_2024/`, `hcad_tables_2024/`, `kinder_tables_2024/`, and so on.

## Download log

Items marked **(verify)** are inferred from file dates and contents, not from the download page.

| Dataset | Year | Source URL | Folder | Downloaded | Contents | License / terms |
| --- | --- | --- | --- | --- | --- | --- |
| HCAD parcel shapefile | 2024 | https://hcad.org/pdata/pdata-gis-downloads.html **(verify)** | `raw/hcad/hcad_parcels_2024/` | Nov 21, 2026 | `Parcels.shp`; 1,505,528 polygons; EPSG:2278; file dated Oct 9, 2024 | HCAD public data |
| HCAD parcel geodatabase | 2026 **(verify)** | Unknown **(verify)** | `raw/hcad/hcad_parcels_2026.gdb/` | Oct 5, 2026 **(verify)** | Layer `Parcels`; 1,546,850 MultiPolygon Z; EPSG:2278; adds mailing address and `yr_impr`; 10,793 rows have no account number | **(verify)** |
| OpenStreetMap streets (Overpass API) | Current | https://overpass-api.de/api/interpreter | `raw/osm/streets_area.json` | Nov 21, 2026 | All `highway` ways from motorway to residential, unclassified and living_street (no service roads, alleys or footpaths) in bbox 29.730,-95.418 to 29.755,-95.368; 1,497 ways. Used to build city blocks | ODbL; credit "© OpenStreetMap contributors" |
| OpenStreetMap corridor and cross streets | Current | https://overpass-api.de/api/interpreter | `raw/osm/streets_corridor.json`, `raw/osm/streets_shepherd.json` | Nov 21, 2026 | Westheimer Rd, Elgin St, Dunlavy St, Montrose Blvd, Bagby St, Main St, South Shepherd Dr. Used for the corridor centerline and segment breaks | ODbL |
| Kinder UDP parcel reference table `parcel_info_25b` | 2025 | https://www.kinderudp.org/#/datasetCatalog/b1k6nqj1g684 | `raw/hcad/parcel_info_25b_apr.csv` | Nov 21, 2026 | **Truncated** at 16 MB; parcel-to-Census-block land shares; not needed by this project | Kinder UDP member terms |

## Still to download

| Dataset | Year | Source URL | Notes |
| --- | --- | --- | --- |
| HCAD property tables (`dat_real_acct_v02`, `dat_bldg_v02`, `dat_exteriors`, `dat_land`, `lookup_v02`) | 2024 and other years | https://www.kinderudp.org/#/datasetCatalog/weerzdddrndw, or raw files at https://hcad.org/pdata/pdata-property-downloads.html | Needed for property category and building use; the parcel files don't have them |
| Parcel shapes for earlier years | Before 2024 | Kinder UDP Parcels datasets (2023 and earlier) or HCAD | For year-over-year change |
