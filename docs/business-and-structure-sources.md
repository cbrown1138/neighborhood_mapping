# Business and Structure Data Sources

Sources for two needs from [data-requirements.md](data-requirements.md):

1. **Businesses on each parcel:** name, category, square footage, and whether it is open or closed, for 2024 and other years.
2. **Every structure on each parcel:** each building's use, size and age, plus features like paving and canopies.

Researched November 21, 2026. Items marked **(verify)** are leads, not confirmed facts.

## Recommendation

Start with **HCAD's own yearly public files**. They're free and need no login, they cover both needs, and they go back to 2005–2006, which spans the 2016–2017 city study. Then fill gaps with state license data and open place data.

| Need | Best first source | Fill gaps with |
| --- | --- | --- |
| Business name, category, sq ft | HCAD `t_business_acct` (personal property) | Kinder UDP Infogroup/Data Axle (if Rice-affiliated), Overture or Foursquare places |
| Open or closed, by year | Whether an account is in each year's HCAD file | Comptroller permit dates, TABC license dates, Foursquare `date_closed`, Overture `operating_status` |
| All structures on a parcel | HCAD `building_res`, `building_other`, `extra_features` | City of Houston or StratMap building footprints for shapes and height |

## 1. HCAD public data files (primary)

Download page: <https://hcad.org/pdata/pdata-property-downloads.html>. Field definitions: [HCAD PDATA codebook](https://hcad.org/assets/uploads/pdf/pdataCodebook.pdf).

Each year's files are at `https://download.hcad.org/data/CAMA/<year>/<file>.zip`. Checked on November 21, 2026 with header-only requests:

| File | Years available | 2024 size |
| --- | --- | --- |
| `PP_files.zip` (business personal property) | 2006–2026 | 31 MB |
| `Real_building_land.zip` (buildings, features, land) | 2005–2026 | 201 MB |
| `Real_acct_owner.zip` (real accounts, addresses, values) | 2005–2026 | not checked |
| `Code_description_real.zip`, `Code_description_pp.zip` | not checked | small |

The Kinder UDP "HCAD – Property characteristics and tax assessments" datasets are cleaned-up copies of these same files. For example, `dat_biz_acct_v02` is `t_business_acct`. Kinder adds data dictionaries and a lookup table, but the raw HCAD files cover more years and need no login.

### Businesses: `t_business_acct.txt` (in `PP_files.zip`)

One row per business personal property account (7-digit `acct`) per tax year. Useful columns:

| Column | Meaning |
| --- | --- |
| `tax_year` | Tax year |
| `bus_name` | Business name |
| `name` | Owner name |
| `site_addr` | Location address |
| `sic`, `sic_dscr` | SIC industry code and description (lookup: `desc_t_03_sic_code.txt`) |
| `sqft` | Square footage |
| `class_code`, `class_code_dscr` | Personal property state class |
| `asd_val`, `prior_asd_val` | Assessed value this year and last year |
| `key_map` | Key Map grid ID |

- **Open or closed:** HCAD has no status field. An account in a year's file means the business had taxable property at that location on January 1 of that year. An account that disappears from later years most likely closed or moved. Compare yearly files to get opening and closing years.
- **Linking to parcels:** there's no real-property (13-digit) account number in this file. Match on `site_addr` to the parcel's `LocAddr`, and match by hand anything that fails.
- **Gaps:** Texas exempts business personal property worth under $2,500 (Tax Code §11.145) **(verify)**, so some very small businesses may have no account. Nonprofits, churches and government uses also may not appear.
- **Codebook caveat:** several column descriptions in the codebook are shifted by a row. For example, `mail_zip` is described as "Location Street Name." Trust the header row in the file over the codebook.

### Structures: `Real_building_land.zip`

Several buildings on one parcel share an `acct` and are numbered by `bld_num`.

| File | What it holds | Key columns |
| --- | --- | --- |
| `building_other.txt` | Commercial and other non-residential buildings | `bld_num`, `property_use_cd`, `impr_tp` (building type), `impr_mdl_cd` (building style, such as service station or warehouse), `structure` (class), `date_erected`, `eff`, `yr_remodel`, `im_sq_ft`, `gross_ar`, `base_ar`, `heat_ar`, `nra` (net rentable area), `units`, `prop_nm`, `occ_rt` |
| `building_res.txt` | Residential buildings | Same building columns, minus the income fields |
| `extra_features.txt`, `extra_features_detail1/2.txt` | Site improvements such as paving, canopies, sheds, pools and detached garages (lookup: `desc_r_10_extra_features.txt`) | `bld_num`, feature code, units |
| `fixtures.txt` | Stories, bedrooms, bathrooms, elevators, wall height | `bld_num`, type, units |
| `structural_elem1.txt`, `structural_elem2.txt` | Condition, grade, exterior wall, foundation (residential, then commercial and exempt) | `bld_num`, `code`, `type` |
| `land.txt` | Land use lines, acreage, units | |

Lookups for building type, style and class are in `Code_description_real.zip` (`desc_r_02` to `desc_r_04`).

This is the best source for several **negative** categories in the README. Building style can flag gas stations, auto shops, storage and parking garages, and extra features can flag paved surface lots and fuel canopies **(verify which codes)**.

## 2. Business listings

| Source | Fields | Years | Access and license | Notes |
| --- | --- | --- | --- | --- |
| **Kinder UDP "Businesses"** (Infogroup / Data Axle), [dataset 3vmre8rvm563](https://www.kinderudp.org/#/datasetCatalog/3vmre8rvm563) | Name, address, lat/lon, SIC, NAICS, square footage, employees, sales volume, franchise code | 2017–2023, one file per year | **Rice University faculty, staff and students only.** Request through the UDP General Inquiry Form. Not downloadable | Closest match to all four fields. Year-to-year presence gives open and closed. Data Axle terms usually ban republishing raw records |
| **Kinder UDP "Food Businesses in Harris County"** | HCAD-derived food businesses: grocery, convenience, restaurants, fast food | 2022 | Members, downloadable | Handy cross-check for food categories |
| **Data Axle historical files** via university libraries | Same as above, plus year established | 1997 onward at some libraries | Library affiliates. Rice's Fondren Library Geospatial Data Center is Kinder's source | Ask Fondren whether it can provide years before 2017 |
| **Texas Comptroller, Active Sales Tax Permit Holders** ([data.gov](https://catalog.data.gov/dataset/active-sales-tax-permit-holders)) | Outlet name and address, outlet NAICS, permit issue date, first sales date | Current snapshot only | Public | **Active permits only**, so closures drop out instead of being flagged. Save a copy each year. The first sales date gives an opening date. NAICS codes are self-reported |
| **TABC License Information** ([data.gov](https://catalog.data.gov/dataset/tabc-license-information); [record layout](https://www.tabc.texas.gov/static/sites/default/files/2020-08/public-roster-record-layout.pdf)) | Trade name, location address, license type, original issue date, status, expiration | Current, with original issue dates | Public | Bars, restaurants that serve alcohol, liquor stores. Status and expiration show closures |
| Texas Comptroller, Mixed Beverage Gross Receipts **(verify)** | Monthly alcohol sales by location | About 2007 onward **(verify)** | Public, on data.texas.gov | Monthly receipts show when a bar or restaurant was open |
| **Overture Maps places** ([schema](https://docs.overturemaps.org/schema/reference/places/place)) | Name, categories, address, point, [`operating_status`](https://docs.overturemaps.org/schema/reference/places/types/operating_status/) (`open`, `temporarily_closed`, `permanently_closed`), confidence | Monthly releases; older releases are archived **(verify how far back)** | Open license **(verify which)** | Good for current categories and closures |
| **Foursquare Open Source Places** ([schema](https://docs.foursquare.com/data-products/docs/places-os-data-schema)) | Name, categories, address, point, `date_created`, `date_refreshed`, `date_closed` | Current, with dates | Apache 2.0 | `date_closed` is when Foursquare flagged it closed, not the real closing date |
| OpenStreetMap | Name, shop or amenity tags, sometimes `opening_date` | Current; history files for past years | ODbL | Already used in this project for streets |
| City of Houston permits ([weekly eReports](https://www.houstontx.gov/planning/DevelopRegs/docs_pdfs/Permit_eReport/2024/Web%20eReport%2002-26-24.html)) | Address, permit type, free-text description that often includes use and square footage | About 2015 onward | Public | Shows remodels and changes of use. Needs text parsing |
| City of Houston Certificates of Occupancy | Occupant, use, square footage | Buildings since 1988 | **By request** to the [Occupancy Inspections office](https://www.houstonpermittingcenter.org/building-code-enforcement/occupancy-inspections), or by a Public Information Act request | No bulk open dataset found |

## 3. Building footprints (shapes of structures)

HCAD's building tables have sizes but no shapes. These sources draw each building:

| Source | Date | Notes |
| --- | --- | --- |
| City of Houston "BldgFootprints with height" ([COH GIS server](https://geohwp.houstontx.gov/arcgis/rest/services/02_BaseData_Boundaries/Other/MapServer/4)) | October 2019 | Includes parcel number and height. Public domain |
| H-GAC 2018 LiDAR building footprints (on the same COH server) | 2018 | Some false buildings from misclassified LiDAR |
| TxGIO StratMap building footprints ([service](https://feature.geographic.texas.gov/arcgis/rest/services/Buidlings/TxGIO_Building_Footprints/MapServer/0)) | 2026 layer listed | Statewide **(verify fields)** |
| Overture Maps buildings, Microsoft building footprints | Current | Open; heights for some buildings |

## First coverage check (2024)

The 2024 HCAD files are in `data/raw/hcad/hcad_tables_2024/`. They were matched against the 933 parcels in `data/processed/westheimer-parcels-2024.geojson`. The building counts come from a one-off check. The business match is now [scripts/build_corridor_businesses.py](../scripts/build_corridor_businesses.py). It writes the map's `data/processed/westheimer-businesses-<year>.json` (trade names only) and, git-ignored, `data/interim/corridor-businesses-<year>.csv` (with legal owner names) and `data/interim/corridor-unmatched-commercial-<year>.csv`.

- **Buildings:** `building_other` has 301 commercial buildings on 221 parcels, with up to 6 per parcel. `building_res` has 656 residential buildings on 577 parcels. `extra_features` has 761 rows on 382 parcels; the most common are heavy concrete paving (`PvHCnc`), asphalt paving (`PavAsp`) and carports (`CpRfSl`).
- **Businesses:** matching `t_business_acct.site_addr` to the parcel's `site_addr_1` on house number and street name finds **278 businesses on 143 parcels**, including **126 of the 198 commercial (F) parcels**. 262 of the 278 have square footage.
  - 215 match exactly. 63 are **approximate**: tenants with their own house number in a strip center, given to the parcel with the nearest number on the same street, hundred block and side of the street (within 50).
  - A ZIP check is still needed because direction is dropped from street names: without it, 2401 **N** Shepherd (the Heights) matched a corridor parcel on S Shepherd. So a business must have a ZIP that its street has near the corridor, in either the parcel shapefile or `real_acct.txt`.
  - The ZIP is not part of the match key. Westheimer is the 77019/77098 line, and the two files often disagree: the shapefile puts 1712, 1740, 1756, 1800, 1822 and 2036 Westheimer in 77019 while their businesses say 77098. When the ZIP was in the key (until Nov 28, 2026), those 8 businesses fell back to an approximate match on a neighboring parcel, and their own parcels were scored by building type.
  - 30 accounts were left out as not a business at the site: vehicle-only (24), home businesses (5) and one vessel account. Leased equipment, cell sites, billboards and utilities are also excluded by schedule code.
  - 16 businesses are at an address several corridor parcels share, such as condos or split lots. Each is given to one parcel (a commercial one when possible) and flagged `ambiguous`.
  - `name` is the trade name ("CATBIRDS"); `bus_name` is the legal owner, often a private person for sole proprietors. The map shows only the trade name.
  - Known misses: HCAD lists Holly Nails (1407 Westheimer) with ZIP 77077, so the ZIP check rejects it; the HPD storefront at 802 Westheimer has no parcel number close enough.
- **Unmatched commercial parcels** (72) are a mix of surface lots and vacant land (many addressed `0 …`), multi-tenant buildings whose tenants use another address, and possibly empty storefronts. They need a manual check.
- **Address detail:** units are often written with no "STE" prefix (`120 WESTHEIMER RD K`), so match on house number and street name, not the full string.
- **Data quirk:** 8 of 181,171 rows in `t_business_acct` have a blank or garbled `tax_year`, probably from stray tabs or line breaks in a field. Filter on `tax_year == "2024"`.

## Suggested next steps

1. Map SIC codes to the project's categories and rankings in `data/reference/crosswalk.csv`.
2. Download the same five zips for 2016 or 2017, and a few years in between, to get opening and closing years.
3. Check the unmatched commercial parcels against Street View, Overture or Foursquare.
4. If you're Rice-affiliated, request the 2017–2023 Infogroup files from Kinder UDP as a cross-check.
