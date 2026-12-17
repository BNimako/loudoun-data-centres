"""Build the tidy tables in data/processed from the raw county extracts in data/raw.

Raw inputs
  loudoun_data_centres.csv   one row per building in data centre use (year_built 1000 = no year recorded)
  loudoun_tracts_2020.json   [tract, population 2020, housing units 2020, simplified boundary ring]
"""
import os
import csv
import json
import numpy as np
from matplotlib.path import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "processed")
os.makedirs(OUT, exist_ok=True)

COUNTY_FIPS = "51107"  # Virginia (51), Loudoun County (107)
LAT0 = 39.1
KX, KY = 111.32 * np.cos(np.radians(LAT0)), 110.57  # km per degree near the county


def area_km2(ring):
    r = np.array(ring)
    x, y = r[:, 0] * KX, r[:, 1] * KY
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


tracts = json.load(open(os.path.join(RAW, "loudoun_tracts_2020.json")))
rows = list(csv.DictReader(open(os.path.join(RAW, "loudoun_data_centres.csv"))))
pts = np.array([[float(r["lon"]), float(r["lat"])] for r in rows])

# assign each building to the tract that contains it
tract_of = [""] * len(rows)
counts = {}
for t in tracts:
    inside = Path(np.array(t[3])).contains_points(pts)
    counts[t[0]] = int(inside.sum())
    for i in np.where(inside)[0]:
        tract_of[i] = t[0]
assert all(tract_of), "a building fell outside every tract"


def year(r):
    return None if r["year_built"] == "1000" else int(r["year_built"])


# buildings
with open(os.path.join(OUT, "loudoun_data_centre_buildings.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "year_built", "longitude", "latitude", "tract_2020", "tract_geoid_2020"])
    for i, (r, tc) in enumerate(zip(rows, tract_of), 1):
        y = year(r)
        w.writerow([f"DC{i:03d}", "" if y is None else y, r["lon"], r["lat"], tc, COUNTY_FIPS + tc])

json.dump({"type": "FeatureCollection", "features": [
    {"type": "Feature",
     "properties": {"id": f"DC{i:03d}", "year_built": year(r), "tract_2020": tc},
     "geometry": {"type": "Point", "coordinates": [float(r["lon"]), float(r["lat"])]}}
    for i, (r, tc) in enumerate(zip(rows, tract_of), 1)]},
    open(os.path.join(OUT, "loudoun_data_centre_buildings.geojson"), "w"))

# tracts
with open(os.path.join(OUT, "loudoun_tracts_2020.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["tract_2020", "tract_geoid_2020", "population_2020", "housing_units_2020",
                "area_km2_approx", "housing_units_per_km2", "data_centre_buildings", "has_data_centre"])
    for t in sorted(tracts, key=lambda t: t[0]):
        a = area_km2(t[3])
        w.writerow([t[0], COUNTY_FIPS + t[0], t[1], t[2], round(a, 2), round(t[2] / a, 1),
                    counts[t[0]], "yes" if counts[t[0]] else "no"])

json.dump({"type": "FeatureCollection", "features": [
    {"type": "Feature",
     "properties": {"tract_2020": t[0], "tract_geoid_2020": COUNTY_FIPS + t[0], "population_2020": t[1],
                    "housing_units_2020": t[2], "data_centre_buildings": counts[t[0]]},
     "geometry": {"type": "Polygon", "coordinates": [t[3]]}} for t in tracts]},
    open(os.path.join(OUT, "loudoun_tracts_2020.geojson"), "w"))

# buildings added per year
yrs = [year(r) for r in rows if year(r) is not None]
with open(os.path.join(OUT, "buildings_by_year.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["year_built", "buildings_added", "cumulative_dated_buildings"])
    c = 0
    for y in range(min(yrs), max(yrs) + 1):
        n = yrs.count(y)
        c += n
        if n or y >= 2000:
            w.writerow([y, n, c])

# headline figures
pop = sum(t[1] for t in tracts)
pop_host = sum(t[1] for t in tracts if counts[t[0]])
hu = sum(t[2] for t in tracts)
hu_host = sum(t[2] for t in tracts if counts[t[0]])
GIS_LU = "Loudoun County GIS, Land Use Existing Structures"
GIS_CT = "Loudoun County GIS, Census 2020 Tracts"
BUDGET = "Loudoun County, Data Centers, Tax Revenues and the County Budget"
with open(os.path.join(OUT, "headline_figures.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["measure", "value", "unit", "source"])
    for r in [
        ["Buildings in data centre use (as of 1 July 2025)", len(rows), "buildings", GIS_LU],
        ["Buildings with a recorded build year", len(yrs), "buildings", GIS_LU],
        ["Buildings with no recorded build year", len(rows) - len(yrs), "buildings", GIS_LU],
        ["Dated buildings added 2019 to mid-2025", sum(y >= 2019 for y in yrs), "buildings", GIS_LU],
        ["Census tracts (2020) in Loudoun", len(tracts), "tracts", GIS_CT],
        ["Tracts containing at least one data centre building", sum(1 for v in counts.values() if v), "tracts",
         "Calculated (point in simplified tract polygon)"],
        ["Loudoun population 2020", pop, "people", GIS_CT],
        ["Residents of tracts containing a data centre (2020)", pop_host, "people", "Calculated"],
        ["Share of residents in a tract with a data centre", round(100 * pop_host / pop, 1), "per cent", "Calculated"],
        ["Loudoun housing units 2020", hu, "units", GIS_CT],
        ["Housing units in tracts containing a data centre", hu_host, "units", "Calculated"],
        ["Data centres' share of commercial parcels", 4, "per cent (approx.)", BUDGET],
        ["Data centres' share of general fund revenue (FY2026)", 38, "per cent (approx.)", BUDGET],
    ]:
        w.writerow(r)

print(f"{len(rows)} buildings, {len(yrs)} dated, {sum(1 for v in counts.values() if v)} host tracts, "
      f"{pop_host:,} of {pop:,} residents ({100 * pop_host / pop:.1f}%) in a host tract")
