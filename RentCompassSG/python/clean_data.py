# Clean raw CSV files and save tidy tables into data/tables/
import os
import numpy as np
import pandas as pd

RAW = "raw/"
OUT = "data/tables/"
os.makedirs(OUT, exist_ok=True)

MATURE = [
    "ANG MO KIO", "BEDOK", "BISHAN", "BUKIT MERAH", "BUKIT TIMAH",
    "CENTRAL", "CLEMENTI", "GEYLANG", "KALLANG/WHAMPOA", "MARINE PARADE",
    "PASIR RIS", "QUEENSTOWN", "SERANGOON", "TAMPINES", "TOA PAYOH",
]

SPECIAL_NAMES = {
    "KALLANG/WHAMPOA": "Kallang/Whampoa",
    "CENTRAL": "Central Area",
    "CENTRAL AREA": "Central Area",
}

# Match 2-3 letter town codes in the property file to full names
TOWN_CODES = {
    "AMK": "ANG MO KIO", "BB": "BUKIT BATOK", "BD": "BEDOK", "BH": "BISHAN",
    "BM": "BUKIT MERAH", "BP": "BUKIT PANJANG", "BT": "BUKIT TIMAH",
    "CCK": "CHOA CHU KANG", "CL": "CLEMENTI", "CT": "CENTRAL", "GL": "GEYLANG",
    "HG": "HOUGANG", "JE": "JURONG EAST", "JW": "JURONG WEST",
    "KWN": "KALLANG/WHAMPOA", "MP": "MARINE PARADE", "PG": "PUNGGOL",
    "PRC": "PASIR RIS", "QT": "QUEENSTOWN", "SB": "SEMBAWANG", "SGN": "SERANGOON",
    "SK": "SENGKANG", "TAP": "TAMPINES", "TG": "TENGAH", "TP": "TOA PAYOH",
    "WL": "WOODLANDS", "YS": "YISHUN",
}

AGE_LABELS = {
    "15-19": "15 to 19", "20-24": "20 to 24", "25-29": "25 to 29",
    "30-34": "30 to 34", "35-39": "35 to 39", "40-44": "40 to 44",
    "45-49": "45 to 49", "50-54": "50 to 54", "55-59": "55 to 59",
    "60_and_over": "60 and over",
}

FLAT_MAP = {
    "2 ROOM": "2-RM", "3 ROOM": "3-RM", "4 ROOM": "4-RM",
    "5 ROOM": "5-RM", "EXECUTIVE": "EXEC",
}


def clean_text(text):
    # Remove extra spaces (fixes "QUEENSTOWN " with trailing space)
    return " ".join(str(text).split())


def nice_name(town):
    t = clean_text(town)
    if t in SPECIAL_NAMES:
        return SPECIAL_NAMES[t]
    if t == "" or t == "nan":
        return ""
    words = [w[0].upper() + w[1:].lower() for w in t.split()]
    return " ".join(words)


def get_p25(col):
    return col.describe()["25%"]


def get_p75(col):
    return col.describe()["75%"]


def keep_last(col):
    return col.iloc[-1]


def count_yes(col):
    return int((col == "Y").sum())


# 1. Rental approvals (January 2021 to November 2026)
rent = pd.read_csv(RAW + "rent_approvals_2021_2026.csv")
rent["town"] = rent["town"].apply(clean_text).apply(nice_name)
rent["flat_type"] = rent["flat_type"].apply(clean_text)
rent["year"] = rent["rent_approval_date"].str.slice(0, 4).astype(int)

rent_yr = rent.groupby(["year", "town", "flat_type"])["monthly_rent"].agg(["median", "count"]).reset_index()
rent_yr.columns = ["year", "town", "flat_type", "median_rent", "approvals"]
rent_yr["median_rent"] = np.round(rent_yr["median_rent"]).astype(int)
rent_yr.to_csv(OUT + "rent_approvals_yearly.csv", index=False)

# Current 2026 snapshot for best-value rankings
rent_26 = rent.query('rent_approval_date >= "2026-01" and rent_approval_date <= "2026-11"')
rent_26 = rent_26.groupby(["town", "flat_type"])["monthly_rent"].agg(["median", get_p25, get_p75, "count"]).reset_index()
rent_26.columns = ["town", "flat_type", "median_rent", "p25", "p75", "rentals"]
for col in ["median_rent", "p25", "p75"]:
    rent_26[col] = np.round(rent_26[col]).astype(int)
rent_26.to_csv(OUT + "rent_2026.csv", index=False)

# 2. Quarterly median rent (drop missing cells and keep last of duplicate quarters)
q = pd.read_csv(RAW + "median_rent_quarterly.csv")
for col in ["town", "flat_type", "quarter", "median_rent"]:
    q[col] = q[col].apply(clean_text)

keep_types = ["2-RM", "3-RM", "4-RM", "5-RM", "EXEC"]
q = q.query('median_rent != "na" and median_rent != "-" and flat_type in @keep_types').copy()
q["median_rent"] = q["median_rent"].astype(float)
q = q.groupby(["quarter", "town", "flat_type"])["median_rent"].agg(keep_last).reset_index()
q["town"] = q["town"].apply(nice_name)
q["year"] = q["quarter"].str.slice(0, 4).astype(int)
q = q.sort_values(["quarter", "town", "flat_type"]).reset_index(drop=True)
q.to_csv(OUT + "quarterly_rent.csv", index=False)

q20 = q.query("year >= 2020 and year <= 2026")
q20.to_csv(OUT + "quarterly_rent_2020_2026.csv", index=False)

yr_rent = q20.groupby(["year", "town", "flat_type"])["median_rent"].agg(["mean", "count"]).reset_index()
yr_rent.columns = ["year", "town", "flat_type", "avg_median_rent", "quarters_reported"]
yr_rent["avg_median_rent"] = np.round(yr_rent["avg_median_rent"]).astype(int)
yr_rent.to_csv(OUT + "rent_yearly_2020_2026.csv", index=False)

# 3. Resale flat prices and flat age (2017 to 2026)
resale = pd.read_csv(RAW + "resale_2017_2026.csv")
resale["town"] = resale["town"].apply(clean_text).apply(nice_name)
resale["flat_type"] = resale["flat_type"].apply(lambda x: FLAT_MAP[clean_text(x)] if clean_text(x) in FLAT_MAP else "")
resale = resale[resale["flat_type"] != ""].copy()
resale["year"] = resale["month"].str.slice(0, 4).astype(int)
month_num = resale["month"].str.slice(5, 7).astype(int)
resale["quarter"] = resale["year"].astype(str) + "-Q" + (((month_num - 1) // 3) + 1).astype(str)

# Keep quarters with at least 3 sales so medians stay steady
rq = resale.groupby(["quarter", "town", "flat_type"])["resale_price"].agg(["median", "count"]).reset_index()
rq.columns = ["quarter", "town", "flat_type", "median_price", "sales"]
rq["median_price"] = np.round(rq["median_price"]).astype(float)
rq["year"] = rq["quarter"].str.slice(0, 4).astype(int)
rq = rq[rq["sales"] >= 3].sort_values(["quarter", "town", "flat_type"]).reset_index(drop=True)
rq.to_csv(OUT + "resale_quarterly.csv", index=False)
rq.query("year >= 2020 and year <= 2026").to_csv(OUT + "resale_quarterly_2020_2026.csv", index=False)

r20 = resale.query("year >= 2020 and year <= 2026")
ry = r20.groupby(["year", "town", "flat_type"]).agg({
    "resale_price": ["median", "count"],
    "floor_area_sqm": "median",
    "lease_commence_date": "median",
}).reset_index()
ry.columns = ["year", "town", "flat_type", "median_price", "sales", "median_sqm", "median_lease"]
ry["median_price"] = np.round(ry["median_price"]).astype(int)
ry["median_sqm"] = np.round(ry["median_sqm"], 1)
ry["median_lease"] = np.round(ry["median_lease"]).astype(int)
ry["flat_age"] = ry["year"] - ry["median_lease"]
ry.to_csv(OUT + "resale_2020_2026.csv", index=False)

# Recent sales to estimate 2026 flat age
rec = resale.query('month >= "2025-10"')
ra = rec.groupby(["town", "flat_type"]).agg({
    "resale_price": ["median", "count"],
    "lease_commence_date": "median",
    "floor_area_sqm": "median",
}).reset_index()
ra.columns = ["town", "flat_type", "median_price", "sales", "median_lease", "median_sqm"]
ra["median_price"] = np.round(ra["median_price"]).astype(int)
ra["flat_age"] = np.round(2026 - ra["median_lease"], 1)
ra["median_sqm"] = np.round(ra["median_sqm"], 1)
ra[["town", "flat_type", "median_price", "flat_age", "median_sqm", "sales"]].to_csv(OUT + "resale_age.csv", index=False)

# 4. Workplaces and OneMap commutes
hubs = pd.read_csv(RAW + "onemap_hubs.csv")
wp = hubs[["hub", "label", "park_per_day", "lat", "lon"]].copy()
wp.columns = ["workplace", "label", "park_per_day", "lat", "lon"]
wp.to_csv(OUT + "workplaces.csv", index=False)

pt = pd.read_csv(RAW + "onemap_routes_pt.csv")
pt["town"] = pt["town"].apply(nice_name)
pt_t = pt.groupby(["town", "hub"]).agg({
    "min": ["median", "min", "max"],
    "fare": "median",
    "transfers": "median",
    "walk_min": "median",
}).reset_index()
pt_t.columns = ["town", "workplace", "median_min", "fastest_min", "slowest_min", "fare", "transfers", "walk_min"]
for col in ["median_min", "fastest_min", "slowest_min", "walk_min"]:
    pt_t[col] = np.round(pt_t[col], 1)
pt_t["fare"] = np.round(pt_t["fare"], 2)
pt_t.to_csv(OUT + "commute_pt.csv", index=False)

car = pd.read_csv(RAW + "onemap_routes_drive.csv")
car["town"] = car["town"].apply(nice_name)
car_t = car.groupby(["town", "hub"]).agg({"drive_min": "median", "drive_km": "median"}).reset_index()
car_t.columns = ["town", "workplace", "drive_min", "drive_km"]
car_t["drive_min"] = np.round(car_t["drive_min"], 1)
car_t["drive_km"] = np.round(car_t["drive_km"], 2)
car_t.to_csv(OUT + "commute_car.csv", index=False)

# 5. Town facts, distance to city centre, and housing stock
towns = pd.read_csv(RAW + "town_facts.csv")
towns["town"] = towns["town"].apply(clean_text)
towns["mature"] = towns["town"].apply(lambda t: 1 if t in MATURE else 0)
towns["bus_stops_per_km2"] = np.round(towns["bus_stops"] / towns["area_km2"], 1)

blocks = pd.read_csv(RAW + "onemap_blocks.csv")
blocks["town"] = blocks["town"].apply(clean_text)
towns["lat"] = towns["town"].map(blocks.groupby("town")["lat"].agg("mean"))
towns["lon"] = towns["town"].map(blocks.groupby("town")["lon"].agg("mean"))

# Tengah has no sampled blocks yet, so use its centre point
towns.loc[towns["town"] == "TENGAH", "lat"] = 1.36384
towns.loc[towns["town"] == "TENGAH", "lon"] = 103.72871

cbd = wp.query('workplace == "Raffles Place"').iloc[0]
dx = (towns["lon"] - cbd["lon"]) * 111.3
dy = (towns["lat"] - cbd["lat"]) * 110.6
towns["km_to_cbd"] = np.round(np.sqrt(dx ** 2 + dy ** 2), 1)

# Count homes from residential blocks; count commercial and hawker across all blocks
prop = pd.read_csv(RAW + "hdb_property_info.csv")
prop["town_full"] = prop["bldg_contract_town"].apply(lambda c: TOWN_CODES[clean_text(c)] if clean_text(c) in TOWN_CODES else "")
prop = prop[prop["town_full"] != ""].copy()
prop_res = prop[prop["residential"] == "Y"]

towns["total_dwelling_units"] = towns["town"].map(prop_res.groupby("town_full")["total_dwelling_units"].agg("sum"))
towns["commercial_blocks"] = towns["town"].map(prop.groupby("town_full")["commercial"].agg(count_yes))
towns["hawker_blocks"] = towns["town"].map(prop.groupby("town_full")["market_hawker"].agg(count_yes))
for col in ["total_dwelling_units", "commercial_blocks", "hawker_blocks"]:
    towns.loc[towns[col].notnull() == False, col] = 0
    towns[col] = towns[col].astype(int)

towns["town"] = towns["town"].apply(nice_name)
towns[[
    "town", "mature", "lat", "lon", "km_to_cbd", "mrt_lrt_stations",
    "bus_stops_per_km2", "total_dwelling_units", "commercial_blocks", "hawker_blocks",
]].to_csv(OUT + "towns.csv", index=False)

outline = pd.read_csv(RAW + "sg_outline.csv")
outline["town"] = outline["town"].apply(nice_name)
outline.to_csv(OUT + "sg_outline.csv", index=False)

# 6. Ministry of Manpower median income by age (2020 to 2025)
inc = pd.read_csv(RAW + "income_by_age.csv")
inc["year"] = inc["year"].astype(int)
inc = inc.query("year >= 2020 and year <= 2026")

rows = []
for (yr, band), part in inc.groupby(["year", "age"]):
    male = part.query('sex == "male"')
    female = part.query('sex == "female"')
    if len(male) > 0 and len(female) > 0:
        m = int(male.iloc[0]["median_income_excl_emp_cpf"])
        f = int(female.iloc[0]["median_income_excl_emp_cpf"])
        avg = int(np.floor((m + f) / 2 / 10 + 0.5) * 10)
        label = AGE_LABELS[band] if band in AGE_LABELS else str(band)
        rows.append({"year": yr, "age_group": label, "male": m, "female": f, "average": avg})

inc_all = pd.DataFrame(rows).sort_values(["year", "age_group"]).reset_index(drop=True)
inc_all.to_csv(OUT + "income_2020_2025.csv", index=False)
latest_yr = int(inc_all["year"].max())
inc_all[inc_all["year"] == latest_yr][["age_group", "male", "female", "average"]].to_csv(OUT + "income_2025.csv", index=False)

print("Done cleaning all tables.")
