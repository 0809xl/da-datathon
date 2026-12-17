# Core calculations: true monthly cost, growth, and Pearson correlation
import numpy as np
import pandas as pd

HOURS_PER_MONTH = 173
WEEKS_PER_MONTH = 52 / 12
CAR_EXTRA_MIN = 5
GROWTH_TYPES = ["3-RM", "4-RM", "5-RM", "EXEC"]
DRIVER_KEYS = [
    "km_to_cbd", "cbd_min", "base", "flat_age",
    "mature", "mrt_lrt_stations", "bus_stops_per_km2", "total_dwelling_units",
]


def format_quarter(q):
    # Turn "2026-Q3" into "2026 Quarter 3"
    return q[0:4] + " Quarter " + q[-1]


def quarter_to_num(q):
    # Turn "2026-Q3" into 2026.5 for plotting
    return int(q[0:4]) + (int(q[-1]) - 1) / 4


def age_to_band(age):
    bands = [
        (19, "15 to 19"), (24, "20 to 24"), (29, "25 to 29"), (34, "30 to 34"),
        (39, "35 to 39"), (44, "40 to 44"), (49, "45 to 49"), (54, "50 to 54"),
        (59, "55 to 59"),
    ]
    for limit, name in bands:
        if age <= limit:
            return name
    return "60 and over"


def get_income_for_age(tables, age):
    band = age_to_band(age)
    row = tables["income"].query("age_group == @band")
    if len(row) == 0:
        return band, 4170
    return band, int(row.iloc[0]["average"])


def get_workplace(tables, name):
    return tables["workplaces"].query("workplace == @name").iloc[0]


def get_rent(rent_df, town, home, min_n, room_div):
    if home == "ROOM":
        match = rent_df.query('town == @town and flat_type == "4-ROOM"')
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

    match = rent_df.query("town == @town and flat_type == @home")
    if len(match) == 0 or match.iloc[0]["rentals"] < min_n:
        return None
    r = match.iloc[0]
    if home == "EXECUTIVE":
        name = "Executive"
    else:
        name = home.replace("ROOM", "Room")
    return {
        "rent": float(r["median_rent"]),
        "p25": float(r["p25"]),
        "p75": float(r["p75"]),
        "rentals": int(r["rentals"]),
        "basis": name + " flat median",
    }


def get_commute(tables, town, hub, mode, car_km):
    if mode == "car":
        match = tables["commute_car"].query("town == @town and workplace == @hub")
        if len(match) == 0:
            return None
        r = match.iloc[0]
        park = float(get_workplace(tables, hub)["park_per_day"])
        return {
            "min": float(r["drive_min"]) + CAR_EXTRA_MIN,
            "cost": float(r["drive_km"]) * car_km + park / 2,
            "km": float(r["drive_km"]),
        }

    match = tables["commute_pt"].query("town == @town and workplace == @hub")
    if len(match) == 0:
        return None
    r = match.iloc[0]
    return {
        "min": float(r["median_min"]),
        "fastest": float(r["fastest_min"]),
        "slowest": float(r["slowest_min"]),
        "cost": float(r["fare"]),
        "transfers": float(r["transfers"]),
    }


def empty_row(town, reason):
    return {
        "town": town, "missing": reason, "rent": None, "p25": None, "p75": None,
        "rentals": 0, "basis": "", "fare": None, "time": None, "fixed": None,
        "total": None, "sum_min": None, "max_min_trip": None,
        "ok_budget": False, "ok_time": False, "over": None,
    }


def rank_towns(tables, hub, hub2, income, share, home, mode, days, time_value, max_min,
               car_km=0.30, car_fixed=1500, room_div=3.0, min_n=20):
    # True monthly cost = rent + fares + travel time (+ car ownership if driving)
    hubs = [hub]
    if hub2 != "":
        hubs.append(hub2)
    workers = len(hubs)

    budget = income * share / 100
    trips = days * WEEKS_PER_MONTH * 2
    hourly_val = (income / workers / HOURS_PER_MONTH) * (time_value / 100)

    rows = []
    legs_by_town = {}

    for i, t_row in tables["towns"].iterrows():
        town = t_row["town"]
        r_info = get_rent(tables["rent_2026"], town, home, min_n, room_div)
        if r_info is None:
            rows.append(empty_row(town, "rent"))
        else:
            legs = []
            for h in hubs:
                leg = get_commute(tables, town, h, mode, car_km)
                if leg is None:
                    legs = []
                    break
                legs.append(leg)

            if len(legs) == 0:
                rows.append(empty_row(town, "route"))
            else:
                legs_by_town[town] = legs
                fare_total = 0.0
                time_total = 0.0
                mins = []
                for leg in legs:
                    fare_total += leg["cost"] * trips
                    time_total += (leg["min"] / 60) * trips * hourly_val
                    mins.append(leg["min"])

                fixed = car_fixed * workers if mode == "car" else 0.0
                rows.append({
                    "town": town, "missing": "",
                    "rent": r_info["rent"], "p25": r_info["p25"], "p75": r_info["p75"],
                    "rentals": r_info["rentals"], "basis": r_info["basis"],
                    "fare": fare_total, "time": time_total, "fixed": fixed,
                    "total": r_info["rent"] + fare_total + time_total + fixed,
                    "sum_min": sum(mins), "max_min_trip": max(mins),
                    "ok_budget": r_info["rent"] <= budget + 0.0001,
                    "ok_time": max(mins) <= max_min,
                    "over": r_info["rent"] - budget,
                })

    df = pd.DataFrame(rows)
    valid = df[df["missing"] == ""].copy()
    missing = df[df["missing"] != ""].copy()

    fits = valid[(valid["ok_budget"]) & (valid["ok_time"])].sort_values(["total", "town"]).reset_index(drop=True)
    fits["rank"] = list(range(1, len(fits) + 1))
    too_far = valid[(valid["ok_budget"]) & (valid["ok_time"] == False)].sort_values(["total", "town"])
    over = valid[valid["ok_budget"] == False].sort_values(["total", "town"])
    table = pd.concat([fits, too_far, over, missing], ignore_index=True)

    best, cheap, saving, break_even = None, None, 0.0, None
    if len(fits) > 0:
        best = fits.iloc[0]
        cheap = fits.sort_values(["rent", "total"]).iloc[0]
        saving = float(cheap["total"] - best["total"])
        if best["town"] != cheap["town"]:
            diff_min = float(cheap["sum_min"] - best["sum_min"])
            diff_cash = float((best["rent"] + best["fare"] + best["fixed"]) - (cheap["rent"] + cheap["fare"] + cheap["fixed"]))
            if diff_min > 0:
                break_even = max(0.0, diff_cash / (trips * diff_min / 60))

    return {
        "table": table, "eligible": fits, "best": best, "cheap": cheap,
        "budget": budget, "hourly_val": hourly_val, "saving": saving,
        "break_even": break_even, "legs": legs_by_town,
    }


def get_series(tables, market):
    if market == "resale":
        return tables["resale_quarterly"], "median_price"
    return tables["quarterly"], "median_rent"


def get_period_label(series_df, base_year):
    qs = list(series_df["quarter"].unique())
    qs.sort()
    latest = qs[-1]
    if base_year == 2026:
        return "2026 Quarter 1 to " + format_quarter(latest)
    return f"{base_year} average to {format_quarter(latest)}"


def get_growth(series_df, flat_type, base_year, value_col):
    qs = list(series_df["quarter"].unique())
    qs.sort()
    sub = series_df.query("flat_type == @flat_type")

    # 2026 compares Quarter 1 to latest quarter; earlier years use averages
    if base_year == 2026:
        base_qs = ["2026-Q1"]
        late_qs = [qs[-1]]
        min_req = 1
    else:
        base_qs = [q for q in qs if q[0:4] == str(base_year)]
        late_qs = qs[-4:]
        min_req = 3

    base_s = sub.query("quarter in @base_qs").groupby("town")[value_col].agg(["mean", "count"])
    late_s = sub.query("quarter in @late_qs").groupby("town")[value_col].agg(["mean", "count"])
    base_s = base_s[base_s["count"] >= min_req]
    late_s = late_s[late_s["count"] >= min_req]

    rows = []
    for town in base_s.index:
        if town in late_s.index:
            b = float(base_s.at[town, "mean"])
            l = float(late_s.at[town, "mean"])
            rows.append({
                "town": town, "flat_type": flat_type, "base": b,
                "latest": l, "diff": l - b, "growth": (l / b - 1) * 100,
            })

    if len(rows) == 0:
        return pd.DataFrame({"town": [], "flat_type": [], "base": [], "latest": [], "diff": [], "growth": []})
    return pd.DataFrame(rows).sort_values("growth", ascending=False).reset_index(drop=True)


def get_all_growth(series_df, base_year, value_col):
    parts = [get_growth(series_df, ft, base_year, value_col) for ft in GROWTH_TYPES]
    out = pd.concat(parts, ignore_index=True)
    if len(out) == 0:
        return out
    return out.sort_values("growth", ascending=False).reset_index(drop=True)


def get_national_series(series_df, flat_type, value_col):
    sub = series_df.query("flat_type == @flat_type")
    stats = sub.groupby("quarter")[value_col].agg(["median", "count"]).reset_index()
    stats = stats[stats["count"] >= 5]
    return stats[["quarter", "median"]].sort_values("quarter").reset_index(drop=True)


def build_driver_table(tables, base_year, market):
    series_df, value_col = get_series(tables, market)
    df = get_all_growth(series_df, base_year, value_col)
    if len(df) == 0:
        return df

    towns = tables["towns"].set_index("town")
    for col in ["km_to_cbd", "mature", "mrt_lrt_stations", "bus_stops_per_km2", "total_dwelling_units"]:
        df[col] = df["town"].map(towns[col])

    cbd_pt = tables["commute_pt"].query('workplace == "Raffles Place"').set_index("town")
    df["cbd_min"] = df["town"].map(cbd_pt["median_min"])

    resale = tables["resale_age"].query("sales >= 20").copy()
    resale["key"] = resale["town"] + "|" + resale["flat_type"]
    age_map = resale.set_index("key")["flat_age"]
    df["key"] = df["town"] + "|" + df["flat_type"]
    df["flat_age"] = df["key"].map(age_map)
    df = df.drop("key", axis=1)
    return df


def calc_corr(x, y):
    # Pearson correlation coefficient using NumPy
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


def calc_corr_within(driver_df, col):
    # Remove each flat type's average first so flat sizes do not skew the result
    if len(driver_df) == 0:
        return None
    sub = driver_df[driver_df[col].notnull()].copy()
    counts = sub.groupby("flat_type")["flat_type"].transform("count")
    sub = sub[counts >= 3].copy()
    x_diff = sub[col] - sub.groupby("flat_type")[col].transform("mean")
    y_diff = sub["growth"] - sub.groupby("flat_type")["growth"].transform("mean")
    return calc_corr(x_diff, y_diff)


def fit_line(x, y):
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
