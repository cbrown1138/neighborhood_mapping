# Data Requirements

What data this project needs, where each piece can come from, and what shape it must be in for the web map described in [web-map-plan.md](web-map-plan.md).

> **Verify before relying on it.** Data sources, file names and how far back history goes change over time. Items marked **(verify)** are leads to confirm with the provider, not confirmed facts.

## Summary

| # | Data need | Primary source | Needed for |
| --- | --- | --- | --- |
| 1 | Study area boundary | City of Houston or Census GIS | Clipping data and drawing the outline |
| 2 | Parcel polygons | HCAD GIS parcels | The map's shapes |
| 3 | Parcel attributes (address, land use, buildings) | HCAD appraisal data | Neutral residential parcels and some negative uses |
| 4 | Establishments (what business occupies each parcel) | Data Axle, state license data, OpenStreetMap | Positive and negative rankings |
| 5 | Public amenities (parks, libraries, schools) | City, county and state GIS | Positive rankings |
| 6 | Classification crosswalk | Built by this project | Turning categories into rankings |
| 7 | Yearly snapshots of all the above | Same sources, by year | Year-over-year change |

## 1. Study Area Boundary

A single polygon for the Montrose study area.

- **Open issue:** the README calls it the "Montrose Community Tabulation Area", but that isn't a standard Houston boundary. Pick one and document it:
  - City of Houston **Super Neighborhood** boundaries (Montrose falls in Neartown–Montrose) **(verify)**
  - The **Montrose Management District** boundary
  - **TIRZ 27** (the Montrose tax increment zone), used in the [H-GAC Montrose Livable Centers Plan](https://www.h-gac.com/getmedia/6e67a8e3-e215-4aca-ac9b-2451a3ea70df/Montrose-LC-Final-Plan)
  - A set of **Census tracts**, which makes it easy to add demographic data later
- **Format:** GeoJSON or shapefile, reprojected to WGS 84 (EPSG:4326) for the web.
- **Rule:** use the same boundary for every year, so changes come from the neighborhood and not from a moving boundary.

## 2. Parcel Polygons

The outline of every parcel in the study area. These are the shapes drawn on the map.

- **Source:** HCAD publishes parcel GIS data on its public data download pages.
- **Key field:** the HCAD **account number**, which joins the shapes to the attribute tables.
- **History:** HCAD may publish only the current parcel layer. Check whether past years' shapes are available. **(verify)** If they aren't:
  - Use the current shapes for every year, and accept that parcels split or merged over time won't be perfectly accurate.
  - Or save a copy of the parcel layer every year from now on.
- **Known issues to handle:**
  - Parcels that were split or merged between years
  - Condo buildings, where many accounts share one footprint
  - Parcels that are partly inside the boundary (decide whether to include them, clip them, or use their center point)

## 3. Parcel Attributes (HCAD Appraisal Data)

Tables linked to each parcel by account number. HCAD publishes these as yearly text-file downloads. **(verify how far back they go)**

| Need | Typical HCAD data | Used for |
| --- | --- | --- |
| Situs (property) address | Real account table | Popups, matching to business data |
| State property category | Texas category codes (for example A = single-family, B = multifamily, C = vacant land, F1 = commercial, X = exempt) | Finding neutral residential parcels, vacant lots and exempt uses (churches, schools, government) |
| Building use or style | Building tables for non-residential improvements | Finding gas stations, storage facilities, parking garages, auto uses |
| Land and improvement value | Value tables | Possible sign of vacant or abandoned buildings (land value high, building value near zero) |
| Year built | Building tables | Context in popups |
| Owner name | Real account table | Separating public, religious and nonprofit owners |

**What HCAD can't tell you:** HCAD records the property, not the business inside it. A parcel coded as commercial could be a bookstore or a vape shop. That's why the project needs establishment data (section 4).

## 4. Establishments (Businesses on Each Parcel)

A list of businesses with a name, address, category and the years they were open. This drives most positive and negative rankings.

### Main source

- **[Data Axle](https://www.data-axle.com/)** (formerly InfoUSA)
  - Business listings with NAICS and SIC industry codes and coordinates.
  - Historical yearly files exist and are often available free through university or public libraries. Check what the Houston Public Library or a local university offers. **(verify)**
  - ⚠️ **License limits:** Data Axle terms usually ban republishing the raw records. A public web map that shows business names may not be allowed. Check the license before publishing, and consider showing only the category and ranking.

### Supporting and cross-checking sources

| Source | What it covers | Notes |
| --- | --- | --- |
| Texas Comptroller sales tax permit holders | Most retail businesses, with outlet address and start date | Published on [data.texas.gov](https://data.texas.gov/); start dates help with history **(verify fields)** |
| Texas Alcoholic Beverage Commission (TABC) licenses | Bars, restaurants with alcohol, liquor stores | Public license data with issue and expiration dates **(verify)** |
| Texas Office of Consumer Credit Commissioner (OCCC) | Licensed payday and title lenders ("credit access businesses") and pawnshops | Main source for predatory financial businesses **(verify download format)** |
| Texas Comptroller tobacco and e-cigarette retailer permits | Smoke and vape shops, plus convenience stores and gas stations that sell tobacco | Separating dedicated smoke shops from stores that also sell tobacco needs manual review **(verify)** |
| City of Houston business licenses | Game rooms, credit access businesses, sexually oriented businesses, second-hand shops | Only the business types the city regulates |
| [OpenStreetMap](https://www.openstreetmap.org/) | Cafés, restaurants, shops, amenities | Free and open to republish (with attribution); current data is easy to get, and past years can be rebuilt from OSM history files with extra work |
| Google Places, Yelp | Current businesses | Terms of use restrict storing and republishing data; use only for spot checks |

### Required fields

| Field | Example | Notes |
| --- | --- | --- |
| Business name | Brasil Café | |
| Address | 2604 Dunlavy St | Used to match to an HCAD parcel |
| Coordinates | 29.7461, -95.3982 | Used to match by location when address matching fails |
| Category | Café | Project category from the crosswalk (section 6) |
| NAICS code | 722515 | Industry code, when the source provides it |
| Chain or independent | independent | Needed for "independent shops" (positive) and possibly "corporate storefronts" |
| Drive-thru | yes / no | Needed for drive-thru restaurants (negative); rarely in source data, so may need manual tagging |
| First and last year open | 2012 – present | For year-over-year change |
| Source | data-axle | Which source each record came from |

## 5. Public Amenities

Positive places that aren't businesses, often best taken from government GIS data.

| Amenity | Possible source |
| --- | --- |
| Parks | City of Houston Parks and Recreation GIS; Harris County parks |
| Libraries | Houston Public Library branch locations |
| Schools | Texas Education Agency school locations; HISD and private school lists |
| Places of worship | HCAD exempt religious property; OpenStreetMap |
| Community centers | City of Houston facilities; OpenStreetMap |
| Museums | OpenStreetMap; Houston Museum District listings |
| Farmers and outdoor markets | Market websites and listings; these may run only on certain days, so record when they operate |

## 6. Classification Crosswalk

A lookup table, built and kept in this repo, that turns every category into a ranking. It makes the rankings repeatable and open to review.

| Project category | NAICS codes | HCAD codes | Ranking | Notes |
| --- | --- | --- | --- | --- |
| Café | 722515 | | positive | |
| Gas station | 447110, 457110 | building use: service station | negative | NAICS codes changed between versions |
| Payday or title lender | 522291, 522390 | | negative | Confirm against OCCC license list |
| Pawnshop | 522298, 459510 | | negative | |
| Single-family home | | A1 | neutral | |

The NAICS codes above are examples to confirm, not a finished mapping. The crosswalk needs:

- **One row per project category** in the README's classification table
- **Every source code mapped**, so no record is left without a ranking
- **Rules for hard cases**, written down, for example:
  - A convenience store that sells tobacco but isn't a smoke shop
  - A restaurant that has a drive-thru
  - Vacant land versus a surface parking lot
  - Mixed-use buildings with homes above shops
- **The multi-tenant rule** for parcels holding more than one establishment (open question in the web map plan)

## 7. Yearly Snapshots

Year-over-year change needs every dataset above **for each year studied**.

- **Pick the time range** after confirming how far back HCAD appraisal data and Data Axle history go. The shortest source limits the range.
- **Use the same date each year**, for example the January 1 appraisal date, which is HCAD's standard.
- **Keep stable IDs:** HCAD account numbers for parcels, and a project ID for each establishment that stays the same across years.
- **Record every change:** opened, closed, or changed ranking, so the map can show change later.

## Output Data

The processed output for the web map (format details in [web-map-plan.md](web-map-plan.md)):

- `properties.geojson`: one parcel polygon per feature with `id`, `name`, `address`, `category`, `ranking` and `year`
- `montrose-boundary.geojson`: the study area outline

## Storage and Version Control

```
data/
├── raw/          # Original downloads, unchanged; not committed to git
├── interim/      # Cleaned and joined tables; not committed to git
├── processed/    # Final outputs used by the web map
└── reference/
    └── crosswalk.csv   # Category-to-ranking lookup; committed to git
```

- Keep raw and licensed data (such as Data Axle) out of the repo. Add those folders to `.gitignore`, and document how to download each source instead.
- Commit the crosswalk and the processing scripts, so anyone can rebuild the outputs.
- Keep a `data/SOURCES.md` file recording each source's download date, URL, version and license.

## Quality Checks

- Every parcel in the boundary has exactly one ranking.
- Every establishment is matched to a parcel, and unmatched records are listed for review.
- A random sample of rankings (for example 50 parcels) is checked against Google Street View or a site visit.
- Counts per ranking are reasonable from year to year, and big jumps are explained (for example, a data source change).

## Open Questions

- [ ] Which boundary defines the study area?
- [ ] How far back do HCAD appraisal data and parcel shapes go?
- [ ] Which Data Axle years can the project get, and does the license allow a public map?
- [ ] How is a single ranking chosen for a parcel with more than one establishment?
- [ ] How are chain versus independent businesses, and drive-thrus, identified?
- [ ] Are "corporate storefronts" ranked negative?
