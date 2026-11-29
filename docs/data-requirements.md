# Data Requirements

What data this project needs, where each piece can come from, and what shape it must be in for the web map described in [web-map-plan.md](web-map-plan.md).

The study area is the **Lower Westheimer corridor: Westheimer Road from Shepherd Drive to Bagby Street, and Elgin Street from Bagby Street to Main Street**, as defined by the City of Houston's Lower Westheimer Corridor Study (see [section 1](#1-study-area)). Limiting the project to one street means far fewer parcels, so every parcel can be checked by hand.

> **Verify before relying on it.** Data sources, file names and how far back history goes change over time. Items marked **(verify)** are leads to confirm with the provider, not confirmed facts.

## Summary

| # | Data need | Primary source | Needed for |
| --- | --- | --- | --- |
| 1 | Study area: Westheimer Road (Shepherd to Bagby) and Elgin Street (Bagby to Main) centerlines, split into the city study's four segments | City of Houston street data or OpenStreetMap; Lower Westheimer Corridor Study | Choosing which parcels are in the study and grouping them by segment |
| 2 | Parcel polygons | HCAD GIS parcels | The map's shapes |
| 3 | Parcel attributes (address, land use, buildings) | HCAD appraisal data | Neutral residential parcels and some negative uses |
| 4 | Establishments (what business occupies each parcel) | Data Axle, state license data, OpenStreetMap | Positive and negative rankings |
| 5 | Public amenities (parks, libraries, schools) | City, county and state GIS | Positive rankings |
| 6 | Classification crosswalk | Built by this project | Turning categories into rankings |
| 7 | Yearly snapshots of all the above | Same sources, by year | Year-over-year change |
| 8 | Lower Westheimer Corridor Study documents | City of Houston | A 2017 reference point, survey context and cross-checks |

## 1. Study Area

### Definition

The study area follows the City of Houston's [Lower Westheimer Corridor Study](https://www.houstontx.gov/planning/transportation/cmp/lowerwestheimer/project) (2016–2017): **Westheimer Road from Shepherd Drive to Bagby Street, and Elgin Street from Bagby Street to Main Street**, in four segments.

| Segment | From | To |
| --- | --- | --- |
| 1 | Shepherd Drive | Dunlavy Street |
| 2 | Dunlavy Street | Montrose Boulevard |
| 3 | Montrose Boulevard | Bagby Street |
| 4 | Bagby Street (Elgin Street) | Main Street |

Segments 1–3 are on Westheimer Road in Montrose. Segment 4 is on Elgin Street in Midtown.

### Corridor centerline

- **Source:** lines for Westheimer Road and Elgin Street from City of Houston or Harris County street data, or from OpenStreetMap.
- **Clip them** to the stretch from the Shepherd Drive intersection to the Main Street intersection, joining Westheimer and Elgin at Bagby Street.
- **Split it** at Dunlavy Street, Montrose Boulevard and Bagby Street, giving one line per segment.
- **Check it** against the city study's [study area map](https://www.houstontx.gov/sites/default/files/migrated/planning/transportation/CMP/LowerWestheimer/study_area.jpg) and roll plot.

### Which parcels count

A parcel is in the study area if it either:

- touches the right-of-way of Westheimer Road (Shepherd to Bagby) or Elgin Street (Bagby to Main). In practice, that means it lies within a small distance of the centerline, such as 25 m, and is then reviewed by hand.
- has a situs (property) address in HCAD on Westheimer Road or Elgin Street in those ranges.

Two kinds of parcel need extra handling:

- **Corner parcels** that face the corridor but are addressed on a cross street are included by the first rule. That includes corners at Shepherd and Main themselves.
- **Parcels set back from the street,** such as behind a front parking lot, need a manual check. Record each manual decision in the crosswalk notes.

### Whole city blocks (decided Nov 21, 2026)

The map includes **every parcel in each city block that fronts the corridor**, not only the parcels that touch it.

- A city block is an area enclosed by OpenStreetMap street centerlines. Alleys, driveways and footpaths don't split a block.
- A block counts if at least 40 ft of its edge runs along the corridor centerline. Blocks that only touch it at a corner (across Shepherd or Main) are left out.
- **Superblocks are kept whole.** The block holding Courtlandt Place (segment 3, about 22 acres, 87 parcels in 2024) stays in even though most of its houses face Courtlandt Place, a private street that doesn't cross the block. The same applies to the large block at Shepherd Drive (segment 1, about 17 acres).
- Built by `scripts/build_corridor_parcels.py`.

### Output

- A list of HCAD account numbers in the corridor, each tagged with its segment (1 to 4). Every later step filters on this list.
- `westheimer-corridor.geojson`: the corridor outline, with the four segments as separate features.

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
  - Corner parcels at segment breaks (Dunlavy, Montrose, Bagby): assign each to one segment by where its corridor frontage is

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
  - Vacant land versus a surface parking lot. Current rule: land with no building counts as parking if HCAD paving covers at least half of it. On parcels with businesses or buildings, the score is blended toward −1 by the paved share of the land (HCAD paving extra features), so a large lot in front of a shop counts against it. See `scripts/rank_corridor_parcels.py`. Paving includes drive aisles and loading areas, not only parking spaces.
  - Mixed-use buildings with homes above shops
- **The multi-tenant rule** for parcels holding more than one establishment (open question in the web map plan)

## 7. Yearly Snapshots

Year-over-year change needs every dataset above **for each year studied**.

- **Pick the time range** after confirming how far back HCAD appraisal data and Data Axle history go. The shortest source limits the range.
- **Use the same date each year**, for example the January 1 appraisal date, which is HCAD's standard.
- **Keep stable IDs:** HCAD account numbers for parcels, and a project ID for each establishment that stays the same across years.
- **Record every change:** opened, closed, or changed ranking, so the map can show change later.

## 8. Lower Westheimer Corridor Study Documents

The City of Houston's 2016–2017 study is a source in its own right. All files are under `https://www.houstontx.gov/sites/default/files/migrated/planning/transportation/CMP/LowerWestheimer/`.

| Document | File | Use in this project |
| --- | --- | --- |
| Existing land use and transportation analysis (April 2017) | `docs_pdfs/analysis_4202017.pdf` | A 2017 snapshot of land use along the corridor to check this project's rankings against. Over 10 MB, so download it directly |
| Study area map | `study_area.jpg` | Confirming the corridor limits |
| Corridor roll plots | `docs_pdfs/rollplot.pdf`, `docs_pdfs/Full_corridor_roll_plot.pdf` | Parcel-by-parcel view of the street to check the corridor parcel list |
| Project objective, principles and strategies | `Objective_Principles.pdf` | The city's "main street" definition, quoted in the README and the map's About panel |
| Public input and survey results (August 2016) | `Lower_Westheimer_Study_rptSummary.pdf` | Context on how people use the street (more than 440 survey responses; 80% dine there frequently, 62% shop there frequently) |
| Meeting notes and presentations | Several files | Background on community priorities |

Check these documents' terms of use before reproducing their maps or figures on the public web map.

## Output Data

The processed output for the web map (format details in [web-map-plan.md](web-map-plan.md)):

- `properties.geojson`: one parcel polygon per feature with `id`, `name`, `address`, `category`, `ranking`, `segment` and `year`
- `westheimer-corridor.geojson`: the corridor outline, one feature per segment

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

- Every corridor parcel has exactly one ranking.
- Every establishment is matched to a parcel, and unmatched records are listed for review.
- The corridor list is checked by walking or "driving" Westheimer in Google Street View, so no parcel is missed or wrongly included.
- Because the corridor is small, every parcel's ranking is checked against Street View (with its imagery date noted) or a site visit, not just a sample.
- Counts per ranking are reasonable from year to year, and big jumps are explained (for example, a data source change).

## Open Questions

- [x] Which boundary defines the study area? **The full Lower Westheimer Corridor Study area: Westheimer Road from Shepherd Drive to Bagby Street, and Elgin Street from Bagby Street to Main Street.**
- [ ] Is the corridor rule (touching the right-of-way or a Westheimer address) right, or should it reach one parcel deeper?
- [ ] How far back do HCAD appraisal data and parcel shapes go?
- [ ] Which Data Axle years can the project get, and does the license allow a public map?
- [ ] How is a single ranking chosen for a parcel with more than one establishment?
- [ ] How are chain versus independent businesses, and drive-thrus, identified?
- [ ] Are "corporate storefronts" ranked negative?
