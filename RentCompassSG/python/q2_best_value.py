"""Question 2: where would a renter find the best value?

True monthly cost = rent + public transport fares + travel time (+ car ownership if driving)

Run from the python/ folder:
    python q2_best_value.py
"""
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

import model
from common import (
    CARD_WHITE, HOME_NAMES, PALETTE, TABLES,
    draw_town_map, load_tables, money, save_chart, set_chart_style,
)


def _dollar_formatter():
    return mticker.FuncFormatter(lambda x, pos: f"S${x:,.0f}")


def make_breakdown_chart(result, hub_label, width=6.6):
    elig = result["eligible"]
    top = elig.head(10).copy()

    cheap = result["cheap"]
    best = result["best"]
    if cheap is not None and cheap["town"] not in list(top["town"]):
        top = pd.concat([top, elig[elig["town"] == cheap["town"]]], ignore_index=True)

    # Reverse order so rank 1 sits at the top
    top = top.iloc[::-1].reset_index(drop=True)

    names = list(top["town"])
    rent_vals = np.array(top["rent"])
    fare_vals = np.array(top["fare"])
    time_vals = np.array(top["time"])
    car_vals = np.array(top["fixed"])
    has_car = float(np.sum(car_vals)) > 0

    fig, ax = plt.subplots(figsize=(width, max(3.9, 0.40 * len(top) + 1.3)))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    fare_label = "Fuel and parking" if has_car else "Fares"
    ax.barh(names, rent_vals, color=PALETTE["rent"], label="Rent", height=0.64)
    ax.barh(names, fare_vals, left=rent_vals, color=PALETTE["fare"], label=fare_label, height=0.64)
    left_time = rent_vals + fare_vals
    ax.barh(names, time_vals, left=left_time, color=PALETTE["time"], label="Travel time", height=0.64)
    left_car = left_time + time_vals
    if has_car:
        ax.barh(names, car_vals, left=left_car, color=PALETTE["car"], label="Car ownership", height=0.64)

    totals = left_car + car_vals
    offset = max(18.0, float(np.max(totals)) * 0.015)
    for i in range(len(names)):
        t_name = names[i]
        tot = totals[i]
        tag = ""
        text_colour = PALETTE["ink"]
        weight = "normal"
        if best is not None and t_name == best["town"]:
            tag = "  best value"
            text_colour = PALETTE["olive"]
            weight = "bold"
        elif cheap is not None and t_name == cheap["town"]:
            tag = "  cheapest rent"
            text_colour = PALETTE["terracotta"]
            weight = "bold"
        ax.text(tot + offset, i, money(tot) + tag, va="center", fontsize=8.3, color=text_colour, fontweight=weight)

    ax.set_xlim(0, float(np.max(totals)) * 1.44)
    ax.xaxis.set_major_formatter(_dollar_formatter())
    ax.set_xlabel("Monthly cost (Singapore dollars)")
    ax.set_ylabel("")
    ax.set_title("True monthly cost for " + hub_label, loc="left", pad=10, fontsize=10.2)
    ax.legend(fontsize=8.0, loc="upper right", frameon=True, facecolor=CARD_WHITE, edgecolor="#E0DBD0")
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def make_cost_map(tables, result, hub_row, width=7.2):
    elig = result["eligible"]
    best = result["best"]
    cheap = result["cheap"]

    val_dict = {}
    for i, row in elig.iterrows():
        val_dict[row["town"]] = row["total"]

    highlight = {}
    title = "True monthly cost by town"
    if best is not None:
        highlight[best["town"]] = PALETTE["olive"]
        title = f"Best value: {best['town']} (olive)"
        if cheap is not None and cheap["town"] != best["town"]:
            highlight[cheap["town"]] = PALETTE["terracotta"]
            title = title + f" | Cheapest rent: {cheap['town']} (terracotta)"

    work_point = (float(hub_row["lon"]), float(hub_row["lat"]), hub_row["label"])
    fig, ax = plt.subplots(figsize=(width, width * 0.65))
    draw_town_map(
        ax, fig, tables["outline"], tables["towns"], val_dict,
        "YlGn_r", "True monthly cost (Singapore dollars); grey means outside filter or too few rentals",
        title, highlight_dict=highlight, work_point=work_point,
    )
    fig.tight_layout()
    return fig


def make_workplace_chart(ans_df):
    a = ans_df[ans_df["best_cost"].notnull()].sort_values("saving", ascending=True).reset_index(drop=True)
    y_pos = np.arange(len(a))

    fig, ax = plt.subplots(figsize=(8.8, 4.1))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    span = max(300.0, float(max(a["best_cost"].max(), a["cheap_cost"].max()) - min(a["best_cost"].min(), a["cheap_cost"].min())))
    text_pad = max(24.0, span * 0.045)

    for i in range(len(a)):
        r = a.iloc[i]
        ax.plot([r["best_cost"], r["cheap_cost"]], [i, i], color="#C5C0B6", linewidth=2.6)
        if r["saving"] > 0:
            note = f"{r['best_town']}: save {money(r['saving'])} versus {r['cheap_town']}"
        else:
            note = f"{r['best_town']}: cheapest is also best"
        ax.text(max(r["best_cost"], r["cheap_cost"]) + text_pad, i, note, va="center", fontsize=8.3, color=PALETTE["ink"])

    ax.scatter(a["cheap_cost"], y_pos, color=PALETTE["terracotta"], s=95, label="Cheapest-rent town", zorder=3)
    ax.scatter(a["best_cost"], y_pos, color=PALETTE["olive"], s=95, label="Best-value town", zorder=4)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(list(a["workplace"]))
    lo = float(min(a["best_cost"].min(), a["cheap_cost"].min())) - max(80.0, span * 0.14)
    hi = float(max(a["best_cost"].max(), a["cheap_cost"].max())) + max(720.0, span * 1.15)
    ax.set_xlim(lo, hi)
    ax.xaxis.set_major_formatter(_dollar_formatter())
    ax.set_xlabel("True monthly cost (Singapore dollars)")
    ax.set_title("Best-value versus cheapest-rent town by workplace", loc="left", pad=10, fontsize=10.2)
    ax.legend(fontsize=8.2, loc="lower right", frameon=True, facecolor=CARD_WHITE, edgecolor="#E0DBD0")
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def run_question_2(hub="Tampines", home="ROOM", mode="pt", days=5, time_value=50, max_min=120, share=30):
    set_chart_style()
    tables = load_tables()
    income = model.get_age_income(tables, "25 to 29")

    rows = []
    for i, wp_row in tables["workplaces"].iterrows():
        wp_name = wp_row["workplace"]
        res = model.rank_towns(tables, wp_name, "", income, share, home, mode, days, time_value, max_min)
        b = res["best"]
        c = res["cheap"]
        if b is not None and c is not None:
            rows.append({
                "workplace": wp_name,
                "best_town": b["town"],
                "best_cost": int(np.round(b["total"])),
                "commute_minutes": int(np.round(b["max_min_trip"])),
                "cheap_town": c["town"],
                "cheap_cost": int(np.round(c["total"])),
                "saving": int(np.round(res["saving"])),
            })

    ans_df = pd.DataFrame(rows)
    mode_word = "private car" if mode == "car" else "public transport"
    print(f"\nQUESTION 2: Best value for income {money(income)}, {HOME_NAMES[home]}, {mode_word}, {days} days per week\n")
    print(ans_df)
    ans_df.to_csv(TABLES + "best_value_summary.csv", index=False)

    res_hub = model.rank_towns(tables, hub, "", income, share, home, mode, days, time_value, max_min)
    hub_row = model.get_workplace_row(tables, hub)
    if res_hub["best"] is not None:
        slug = hub.lower().replace(" ", "_")
        save_chart(make_breakdown_chart(res_hub, hub_row["label"], width=8.6), f"q2_cost_breakdown_{slug}.png")
        save_chart(make_cost_map(tables, res_hub, hub_row, width=8.6), f"q2_true_cost_map_{slug}.png")
    if len(ans_df) > 0:
        save_chart(make_workplace_chart(ans_df), "q2_best_by_workplace.png")


if __name__ == "__main__":
    run_question_2(hub="Tampines", home="ROOM", mode="pt", days=5, time_value=50, max_min=120, share=30)
