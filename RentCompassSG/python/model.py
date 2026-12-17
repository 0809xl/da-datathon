"""Rent Compass Singapore model using basic Python, NumPy, and pandas.

Question 1 (rental and resale growth, 2020 to 2026):
    - For base years 2020 to 2025: latest 4-quarter average divided by base-year average, minus 1
    - For base year 2026: latest 2026 quarter divided by 2026 Quarter 1, minus 1

Question 2 (best value):
    true monthly cost = rent + fares + travel time (+ car ownership if driving)
"""
import numpy as np
import pandas as pd

HOURS_PER_MONTH = 173       # 40 working hours * 52 weeks / 12 months
WEEKS_PER_MONTH = 52 / 12
CAR_EXTRA_MIN = 5           # extra minutes for parking and walking per drive
GROWTH_TYPES = ["3-RM", "4-RM", "5-RM", "EXEC"]
DRIVER_KEYS = [
    "km_to_cbd", "cbd_min", "base", "flat_age",
    "mature", "mrt_lrt_stations", "bus_stops_per_km2", "total_dwelling_units",
]


def format_quarter(q):
    # Turn "2026-Q3" into "2026 Quarter 3"
    return q[0:4] + " Quarter " + q[-1]


def age_to_band(age):
    """Map any integer age to its Ministry of Manpower income age band."""
    if age <= 19:
        return "15 to 19"
    if age <= 24:
        return "20 to 24"
    if age <= 29:
        return "25 to 29"
    if age <= 34:
        return "30 to 34"
    if age <= 39:
        return "35 to 39"
    if age <= 44:
        return "40 to 44"
    if age <= 49:
        return "45 to 49"
    if age <= 54:
        return "50 to 54"
    if age <= 59:
        return "55 to 59"
    return "60 and over"


def get_age_income(tables, age_group):
    inc = tables["income"]
    row = inc.query("age_group == @age_group")
    if len(row) == 0:
        return 4170
    return int(row.iloc[0]["average"])


def get_income_for_age(tables, age):
    band = age_to_band(age)
    return band, get_age_income(tables, band)


def get_workplace_row(tables, workplace_name):
    wp = tables["workplaces"]
    return wp.query("workplace == @workplace_name").iloc[0]


def get_rent(rent_df, town_name, home_type, min_n, room_div):
    """Look up 2026 median rent for a town and home type, or return None if too few rentals."""
    if home_type == "ROOM":
        match = rent_df.query('town == @town_name and flat_type == "4-ROOM"')
        if len(match) == 0 or match.iloc[0]["rentals"] < min_n:
            return None
        r = match.iloc[0]
        return {
            "rent": float(r["median_rent"]) / room_div,
            "p25": float(r["p25"]) / room_div,
            "p75": float(r["p75"]) / room_div,
            "rentals": int(r["rentals"]),
            "basis": f"4-Room median divided by {room_div:g}",
        }

    match = rent_df.query("town == @town_name and flat_type == @home_type")
    if len(match) == 0 or match.iloc[0]["rentals"] < min_n:
        return None
    r = match.iloc[0]
    pretty = home_type.replace("-", " ").title().replace(" ", "-")
    if home_type == "EXECUTIVE":
        pretty = "Executive"
    return {
        "rent": float(r["median_rent"]),
        "p25": float(r["p25"]),
        "p75": float(r["p75"]),
        "rentals": int(r["rentals"]),
        "basis": pretty + " flat median",
    }


def get_commute(tables, town_name, workplace_name, mode, car_km_cost):
    """Look up one-way commute time and per-trip cost from a town to a workplace."""
    if mode == "car":
        car_df = tables["commute_car"]
        match = car_df.query("town == @town_name and workplace == @workplace_name")
        if len(match) == 0:
            return None
        r = match.iloc[0]
        park_day = float(get_workplace_row(tables, workplace_name)["park_per_day"])
        return {
            "min": float(r["drive_min"]) + CAR_EXTRA_MIN,
            "cost": float(r["drive_km"]) * car_km_cost + park_day / 2,
            "km": float(r["drive_km"]),
        }

    pt_df = tables["commute_pt"]
    match = pt_df.query("town == @town_name and workplace == @workplace_name")
    if len(match) == 0:
        return None
    r = match.iloc[0]
    return {
        "min": float(r["median_min"]),
        "fastest": float(r["fastest_min"]),
        "slowest": float(r["slowest_min"]),
        "cost": float(r["fare"]),
        "transfers": float(r["transfers"]),
        "walk": float(r["walk_min"]),
    }


def rank_towns(tables, hub, hub2, income, share, home, mode, days, time_value, max_min,
               car_km=0.30, car_fixed=1500, room_div=3.0, min_n=20):
    """Rank all 27 towns by true monthly cost for one renter or a couple."""
    hub_list = [hub]
    if hub2 != "":
        hub_list.append(hub2)
    workers = len(hub_list)

    budget = income * share / 100
    trips = days * WEEKS_PER_MONTH * 2
    hourly_time_val = (income / workers / HOURS_PER_MONTH) * (time_value / 100)

    towns_df = tables["towns"]
    rent_df = tables["rent_2026"]

    rows = []
    legs_by_town = {}

    for i, t_row in towns_df.iterrows():
        t_name = t_row["town"]
        r_info = get_rent(rent_df, t_name, home, min_n, room_div)

        if r_info is None:
            rows.append({
                "town": t_name, "missing": "rent", "rent": np.nan, "p25": np.nan, "p75": np.nan,
                "rentals": 0, "basis": "", "fare": np.nan, "time": np.nan, "fixed": np.nan,
                "total": np.nan, "sum_min": np.nan, "max_min_trip": np.nan,
                "ok_budget": False, "ok_time": False, "over": np.nan,
            })
            continue

        legs = []
        route_missing = False
        for h_name in hub_list:
            leg = get_commute(tables, t_name, h_name, mode, car_km)
            if leg is None:
                route_missing = True
                break
            legs.append(leg)

        if route_missing:
            rows.append({
                "town": t_name, "missing": "route", "rent": np.nan, "p25": np.nan, "p75": np.nan,
                "rentals": 0, "basis": "", "fare": np.nan, "time": np.nan, "fixed": np.nan,
                "total": np.nan, "sum_min": np.nan, "max_min_trip": np.nan,
                "ok_budget": False, "ok_time": False, "over": np.nan,
            })
            continue

        legs_by_town[t_name] = legs
        fare_total = 0.0
        time_total = 0.0
        mins = []
        for leg in legs:
            fare_total += leg["cost"] * trips
            time_total += (leg["min"] / 60) * trips * hourly_time_val
            mins.append(leg["min"])

        fixed_cost = car_fixed * workers if mode == "car" else 0.0

        rows.append({
            "town": t_name,
            "missing": "",
            "rent": r_info["rent"],
            "p25": r_info["p25"],
            "p75": r_info["p75"],
            "rentals": r_info["rentals"],
            "basis": r_info["basis"],
            "fare": fare_total,
            "time": time_total,
            "fixed": fixed_cost,
            "total": r_info["rent"] + fare_total + time_total + fixed_cost,
            "sum_min": sum(mins),
            "max_min_trip": max(mins),
            "ok_budget": r_info["rent"] <= budget + 0.0001,
            "ok_time": max(mins) <= max_min,
            "over": r_info["rent"] - budget,
        })

    df = pd.DataFrame(rows)
    valid = df[df["missing"] == ""].copy()
    missing_df = df[df["missing"] != ""].copy()

    eligible = valid[(valid["ok_budget"]) & (valid["ok_time"])].copy()
    eligible = eligible.sort_values("total", kind="mergesort").reset_index(drop=True)

    too_far = valid[(valid["ok_budget"]) & (valid["ok_time"] == False)].sort_values("total", kind="mergesort")
    over_budget = valid[valid["ok_budget"] == False].sort_values("total", kind="mergesort")

    eligible["rank"] = list(range(1, len(eligible) + 1))
    table = pd.concat([eligible, too_far, over_budget, missing_df], ignore_index=True)

    best, cheap, saving, break_even = None, None, 0.0, None
    if len(eligible) > 0:
        best = eligible.iloc[0]
        cheap = eligible.sort_values(["rent", "total"], kind="mergesort").iloc[0]
        saving = float(cheap["total"] - best["total"])
        if best["town"] != cheap["town"]:
            diff_min = float(cheap["sum_min"] - best["sum_min"])
            diff_money = float(
                (best["rent"] + best["fare"] + best["fixed"])
                - (cheap["rent"] + cheap["fare"] + cheap["fixed"])
            )
            if diff_min > 0:
                break_even = max(0.0, diff_money / (trips * diff_min / 60))

    return {
        "table": table,
        "eligible": eligible,
        "best": best,
        "cheap": cheap,
        "budget": budget,
        "hourly_time_val": hourly_time_val,
        "trips": trips,
        "saving": saving,
        "break_even": break_even,
        "hub_list": hub_list,
        "legs_by_town": legs_by_town,
    }


def get_market_series(tables, market="rent"):
    """Return (DataFrame, value_column_name) for either 'rent' or 'resale'."""
    if market == "resale":
        return tables["resale_quarterly"], "median_price"
    return tables["quarterly"], "median_rent"


def get_latest_quarters(series_df):
    qs = list(series_df["quarter"].unique())
    qs.sort()
    return qs[-4:]


def get_period_label(series_df, base_year):
    all_q = list(series_df["quarter"].unique())
    all_q.sort()
    latest_q = all_q[-1]
    if base_year == 2026:
        return f"2026 Quarter 1 to {format_quarter(latest_q)}"
    return f"{base_year} average to {format_quarter(latest_q)}"


def get_growth(series_df, flat_type, base_year=2020, value_col="median_rent"):
    """Calculate growth (%) per town for one flat type (supports base years 2020 to 2026)."""
    all_q = list(series_df["quarter"].unique())
    all_q.sort()
    sub = series_df.query("flat_type == @flat_type")

    if base_year == 2026:
        q_start = "2026-Q1"
        q_end = all_q[-1]
        base_sub = sub[sub["quarter"] == q_start]
        late_sub = sub[sub["quarter"] == q_end]
        base_stats = base_sub.groupby("town")[value_col].agg(["mean", "count"])
        late_stats = late_sub.groupby("town")[value_col].agg(["mean", "count"])
        min_req = 1
    else:
        base_qs = [q for q in all_q if q[0:4] == str(base_year)]
        latest_qs = all_q[-4:]
        base_sub = sub.query("quarter in @base_qs")
        late_sub = sub.query("quarter in @latest_qs")
        base_stats = base_sub.groupby("town")[value_col].agg(["mean", "count"])
        late_stats = late_sub.groupby("town")[value_col].agg(["mean", "count"])
        min_req = 3

    base_stats = base_stats[base_stats["count"] >= min_req]
    late_stats = late_stats[late_stats["count"] >= min_req]

    rows = []
    for t_name in base_stats.index:
        if t_name in late_stats.index:
            b_val = float(base_stats.at[t_name, "mean"])
            l_val = float(late_stats.at[t_name, "mean"])
            g_pct = (l_val / b_val - 1) * 100
            rows.append({
                "town": t_name,
                "flat_type": flat_type,
                "base": b_val,
                "latest": l_val,
                "diff": l_val - b_val,
                "growth": g_pct,
            })

    if len(rows) == 0:
        return pd.DataFrame({"town": [], "flat_type": [], "base": [], "latest": [], "diff": [], "growth": []})
    return pd.DataFrame(rows).sort_values("growth", ascending=False, kind="mergesort").reset_index(drop=True)


def get_all_growth(series_df, base_year=2020, value_col="median_rent"):
    """Combine growth across 3-Room, 4-Room, 5-Room, and Executive flats."""
    parts = [get_growth(series_df, ft, base_year, value_col) for ft in GROWTH_TYPES]
    combined = pd.concat(parts, ignore_index=True)
    if len(combined) == 0:
        return combined
    return combined.sort_values("growth", ascending=False, kind="mergesort").reset_index(drop=True)


def get_national_series(series_df, flat_type, value_col="median_rent"):
    """Median across towns per quarter (only quarters with at least 5 towns)."""
    sub = series_df.query("flat_type == @flat_type")
    stats = sub.groupby("quarter")[value_col].agg(["median", "count"]).reset_index()
    stats = stats[stats["count"] >= 5].copy()
    return stats[["quarter", "median"]].sort_values("quarter").reset_index(drop=True)


def quarter_to_num(q):
    return int(q[0:4]) + (int(q[-1]) - 1) / 4


def build_driver_table(tables, base_year=2020, market="rent"):
    """Attach town and flat-age factors to every town and flat-type growth row."""
    series_df, value_col = get_market_series(tables, market)
    df = get_all_growth(series_df, base_year, value_col)
    if len(df) == 0:
        return df

    towns = tables["towns"].set_index("town")
    df["km_to_cbd"] = df["town"].map(towns["km_to_cbd"])
    df["mature"] = df["town"].map(towns["mature"])
    df["mrt_lrt_stations"] = df["town"].map(towns["mrt_lrt_stations"])
    df["bus_stops_per_km2"] = df["town"].map(towns["bus_stops_per_km2"])
    df["total_dwelling_units"] = df["town"].map(towns["total_dwelling_units"])

    cbd_pt = tables["commute_pt"].query('workplace == "Raffles Place"').set_index("town")
    df["cbd_min"] = df["town"].map(cbd_pt["median_min"])

    resale = tables["resale_age"].query("sales >= 20").copy()
    resale["pair_key"] = resale["town"] + "|" + resale["flat_type"]
    age_lookup = resale.set_index("pair_key")["flat_age"]
    df["pair_key"] = df["town"] + "|" + df["flat_type"]
    df["flat_age"] = df["pair_key"].map(age_lookup)
    df = df.drop("pair_key", axis=1)
    return df


def calc_corr(x, y):
    """Pearson correlation coefficient using NumPy."""
    ax = np.array(x, dtype=float)
    ay = np.array(y, dtype=float)
    if len(ax) < 3:
        return None
    dx = ax - np.mean(ax)
    dy = ay - np.mean(ay)
    denom = np.sqrt(np.sum(dx ** 2) * np.sum(dy ** 2))
    if denom == 0:
        return None
    return float(np.sum(dx * dy) / denom)


def calc_corr_within(driver_df, col_name):
    """Pearson correlation coefficient after removing each flat type's average."""
    if len(driver_df) == 0 or col_name not in driver_df.columns:
        return None
    sub = driver_df[driver_df[col_name].notnull()].copy()
    counts = sub.groupby("flat_type")["flat_type"].transform("count")
    sub = sub[counts >= 3].copy()
    x_diff = sub[col_name] - sub.groupby("flat_type")[col_name].transform("mean")
    y_diff = sub["growth"] - sub.groupby("flat_type")["growth"].transform("mean")
    return calc_corr(x_diff, y_diff)


def fit_line(x, y):
    """Simple straight-line fit y = slope * x + intercept using NumPy."""
    ax = np.array(x, dtype=float)
    ay = np.array(y, dtype=float)
    dx = ax - np.mean(ax)
    dy = ay - np.mean(ay)
    denom = np.sum(dx ** 2)
    if denom == 0:
        return 0.0, float(np.mean(ay))
    slope = float(np.sum(dx * dy) / denom)
    intercept = float(np.mean(ay) - slope * np.mean(ax))
    return slope, intercept
