# Data centres in Loudoun County, Virginia: a first look

Where data centres have been built in Loudoun County, how fast they arrived, and how many people live in the same census tract as one. Everything here comes from the county's own open data and can be rebuilt from this repository in under a minute.

I put this together as groundwork for research on the community impacts of data centres: who gains, who pays, and at what scale.

![Data centre buildings in eastern Loudoun County by year built, with build-up over time and the county's revenue and exposure figures](figures/fig1_map.png)

## What the data show

- Loudoun's land-use records list **223 buildings in data centre use** as of 1 July 2025.
- Of the 184 with a recorded build year, **104 (57%) were added from 2019 onwards**.
- **20 of the county's 75 census tracts** contain at least one of them. About **104,000 people, a quarter of the 2020 population**, live in those tracts.
- According to the county, data centres sit on about **4% of commercial parcels** but provide about **38% of general fund revenue** (FY2026).

These are descriptive counts, not impact estimates. Living in the same tract as a data centre is only a rough sign of being affected (see [Limits](#limits)).

## Repository layout

```
data/
  raw/          county extracts exactly as used by the scripts
  processed/    tidy tables and GeoJSON built from the raw files
figures/        Figure 1 (map) and Figure 2 (framework), PDF and PNG
scripts/
  build_tables.py         raw extracts -> processed tables
  make_fig1_map.py        Figure 1
  make_fig2_framework.py  Figure 2
fonts/          Font Awesome Free (icons in Figure 2)
```

## Reproduce

```
pip install -r requirements.txt
python scripts/build_tables.py
python scripts/make_fig1_map.py
python scripts/make_fig2_framework.py
```

The figures use Liberation Sans (an Arial match) if it is installed and fall back to Arial or the matplotlib default otherwise.

## Data

| File (`data/processed/`) | Contents |
|---|---|
| `loudoun_data_centre_buildings.csv` / `.geojson` | 223 buildings with build year, coordinates and 2020 census tract |
| `loudoun_tracts_2020.csv` / `.geojson` | 75 tracts with 2020 population, housing units, approximate area, housing density and number of data centre buildings |
| `buildings_by_year.csv` | Buildings added per year and the running total |
| `headline_figures.csv` | Every summary number above, with its source |

GitHub draws the `.geojson` files as interactive maps, so you can click on them to explore the data in the browser. `tract_geoid_2020` is the 11-digit census GEOID, so the tables join directly to Census Bureau and American Community Survey data.

## Sources

- **Data centre buildings.** Loudoun County GIS, *Land Use Existing Structures* (BuildOut_LandUse map service, layer 0), filtered to land use `COM_DATA_CENTER`, data as of 1 July 2025. Queried through the county's ArcGIS REST service at logis.loudoun.gov, December 2026.
- **Census tracts.** Loudoun County GIS, *Census 2020 Tracts* (Planning map service, layer 11), with 2020 Census population and housing units. Boundaries were simplified on download. Same service and date.
- **Commercial parcels and revenue shares.** Loudoun County, *Data Centers, Tax Revenues and the County Budget* (loudoun.gov/6409). Both are the county's own rounded figures.

## Limits

- The layer counts buildings, not campuses or megawatts. One campus can hold several buildings, and the floor-area field was empty for every record.
- 39 buildings have no recorded build year, and 2025 is a part year.
- Tract boundaries were simplified (about 300 m tolerance), so areas are approximate. The tract populations still add up to Loudoun's 2020 total of 420,959.
- Buildings are matched to tracts with a point-in-polygon test on the simplified boundaries. A looser match that also counts buildings within about 300 m of a tract edge raises the share of residents from about a quarter to close to a third.
- Sharing a tract with a data centre is a crude exposure measure. Distance, wind direction, noise, power lines and property values all need proper treatment.

## Where this is heading

Figure 2 sets out the wider plan. Each site would be dated from satellite imagery, then linked to parcels, substations and water service areas. Effects on homes, local taxes and air quality would be estimated, and grid and water stress projected under growth and heat. Every model would first be tested on effects planted in advance, so its explanations can be trusted before any result reaches a tract-level ledger of benefits and burdens.

![Proposed framework: map, link, attribute, project and ledger, with a trust layer underneath](figures/fig2_framework.png)

## Licence and citation

Code is released under the MIT licence. The source data are public records published by Loudoun County. Please credit the county and check its terms of use before reusing them. Icons are from Font Awesome Free, under the SIL Open Font Licence 1.1.

If you use this work, please cite it using the details in `CITATION.cff`.

## Author

**Benjamin Kwaku Nimako, PhD**
Explainable machine learning for energy and environmental systems
benjamin.nimako@outlook.com | [linkedin.com/in/bnimako](https://www.linkedin.com/in/bnimako)
