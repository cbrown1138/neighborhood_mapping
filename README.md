# Analyzing an Urban Main Street

**Live map:** https://cbrown1138.github.io/neighborhood_mapping/ (rebuilt from `main` on every push by [.github/workflows/pages.yml](.github/workflows/pages.yml))

Map the establishments and amenities along the Lower Westheimer corridor (Westheimer Road and Elgin Street) in Houston, TX, on a scale from positive to negative, based on how well they promote community and social interaction.

These elements are key to thriving, walkable, connected streets. They give a place its culture and character, turning it into somewhere to gather and a destination, rather than a road people only drive through. The City of Houston calls Lower Westheimer an urban "main street", and this project tests how well the businesses and places along it live up to that.

## Background

From 2016 to 2017, the City of Houston ran the [Lower Westheimer Corridor Study](https://www.houstontx.gov/planning/transportation/cmp/lowerwestheimer/project), an enhanced pre-engineering study led by Public Works and Engineering and Planning and Development. It has since moved into detailed design under Houston Public Works.

The study's objective describes Lower Westheimer as an urban "main street" with an enhanced pedestrian experience. Its guiding principles call for the corridor to:

- support local businesses and the surrounding neighborhoods
- improve access to local businesses
- preserve the local culture and character
- contribute to a "sense of place"

The city study covers the street itself: lanes, sidewalks, transit and parking. This project covers what lines the street: the businesses and amenities that make it a main street or not.

## Research Question

Is Lower Westheimer better off now than at an earlier point in time, in terms of establishments and amenities that support community engagement and cultural growth? In other words, is it working as an urban main street?

Questions the analysis should help answer:

- Is this a street you would want to visit? Which segment?
- Does it hold cultural value for people who live nearby and for people from other areas?
- Does it have a distinct identity?
- Has its character changed over time?

## Scope

### Study Area

The full corridor of the City of Houston's Lower Westheimer Corridor Study: **Westheimer Road from Shepherd Drive to Bagby Street**, and **Elgin Street from Bagby Street to Main Street**, where the street continues east into Midtown.

The city study divides it into four segments, which this project uses as subareas for analysis:

| Segment | From | To |
| --- | --- | --- |
| 1 | Shepherd Drive | Dunlavy Street |
| 2 | Dunlavy Street | Montrose Boulevard |
| 3 | Montrose Boulevard | Bagby Street |
| 4 | Bagby Street (Elgin Street) | Main Street |

Segment 4 lies in Midtown rather than Montrose, so it also allows a comparison between the two neighborhoods.

**Which parcels count:** every parcel in each city block that fronts Westheimer Road (Shepherd to Bagby) or Elgin Street (Bagby to Main), not only the parcels that touch the street (decided Nov 21, 2026). A city block is an area enclosed by OpenStreetMap streets; it counts if at least 40 ft of its edge runs along the corridor. So the map also includes homes on side streets behind the storefronts, such as Courtlandt Place. See [docs/data-requirements.md](docs/data-requirements.md#whole-city-blocks-decided-nov-21-2026) for details.

### Time Period

As far back as HCAD data allows, with year-over-year changes.

### Classification

| Category | Examples |
| --- | --- |
| **Positive** | Libraries, parks, outdoor markets, cafés, restaurants, bars, bookstores, grocery stores, corner stores (excluding gas stations), independent shops, schools, places of worship, community centers, museums, barbershops and salons, sports facilities, farmers markets; also medical offices and personal services (dry cleaners, tailors, tattoo, massage, locksmiths, vets) |
| **Neutral** | All residential buildings; offices, trade and wholesale businesses, unfinished commercial shells, and city or county right-of-way strips |
| **Negative** | Gas stations, predatory businesses (e.g., check cashing), vape and smoke shops, mattress stores, storage facilities, abandoned buildings, surface parking lots and parking garages, vacant land, drive-thru restaurants, pawnshops, auto dealerships, auto shops, rent-to-own, adult stores |

Predatory businesses are only ranked negative once confirmed (for example on the state's payday and title lender license list). HCAD's "finance company" and "collection agency" codes are ranked as offices until then. Fast-food chains are assumed to be drive-thrus; the map labels them "assumed"

### Out of Scope

- Street, road, and transportation conditions (covered by the city's corridor study)
- Housing density

## Data Sources

- [HCAD](https://hcad.org/) (Harris Central Appraisal District): primary source
- [Data Axle](https://www.data-axle.com/): supplemental, if needed
- [Lower Westheimer Corridor Study](https://www.houstontx.gov/planning/transportation/cmp/lowerwestheimer/project) documents: study area, segments, a 2017 analysis of existing land use, and 2016 public survey results

See [docs/data-requirements.md](docs/data-requirements.md) for the full list.

## Deliverable

A web app styled after an [ArcGIS StoryMap](https://storymaps.arcgis.com/). The project has no Esri license, so the goal is to recreate that format as closely as possible with open tools. See [docs/web-map-plan.md](docs/web-map-plan.md).
