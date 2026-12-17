"""Question 1: which towns and flat types saw the fastest rental or resale increases (2020 to 2026),
and which factors go with them?

Run from the python/ folder:
    python q1_rent_growth.py
"""
import textwrap
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

import model
from common import (
    CARD_WHITE, DRIVER_LABELS, FLAT_COLOURS, FLAT_NAMES, PALETTE, TABLES,
    draw_town_map, load_tables, save_chart, set_chart_style,
)


def _dollar_formatter():
    return mticker.FuncFormatter(lambda x, pos: f"S${x:,.0f}")


def _wrap_label(text, width=30):
    return "\n".join(textwrap.wrap(text, width=width))


def _driver_title(col_name, market_label):
    if col_name == "base":
        if market_label.lower() == "resale":
            return "Starting resale price in base year (Singapore dollars)"
        return "Starting monthly rent in base year (Singapore dollars)"
    return DRIVER_LABELS[col_name]


def _quarter_ticks(ax, start_year, end_year):
    years = list(range(int(start_year), int(end_year) + 1))
    ax.set_xticks(years)
    ax.set_xticklabels([str(y) for y in years])


def make_fastest_bar_chart(growth_df, base_year, latest_q, top_n=12, market_label="Rental"):
    top = growth_df.head(top_n).copy()
    top = top.sort_values("growth", ascending=True).reset_index(drop=True)
    n = len(top)

    # Highlight rank 1 in terracotta, ranks 2 and 3 in olive, rest in soft navy
    colours = []
    for i in range(n):
        if i == n - 1:
            colours.append(PALETTE["terracotta"])
        elif i >= n - 3:
            colours.append(PALETTE["olive"])
        else:
            colours.append("#7E92A6")

    fig, ax = plt.subplots(figsize=(7.0, max(3.9, 0.36 * n + 1.2)))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    ax.barh(top["label"], top["growth"], color=colours, height=0.66)

    g_min = float(top["growth"].min()) if n > 0 else 0.0
    g_max = float(top["growth"].max()) if n > 0 else 1.0
    pad = max(0.8, (max(g_max, 0.0) - min(g_min, 0.0)) * 0.03)

    for i in range(n):
        val = float(top.iloc[i]["growth"])
        weight = "bold" if i >= n - 3 else "normal"
        if val >= 0:
            ax.text(val + pad, i, f"{val:+.1f}%", va="center", ha="left", fontsize=8.5, color=PALETTE["ink"], fontweight=weight)
        else:
            ax.text(val - pad, i, f"{val:+.1f}%", va="center", ha="right", fontsize=8.5, color=PALETTE["ink"], fontweight=weight)

    left_lim = min(0.0, g_min - pad * 6.5)
    right_lim = max(0.0, g_max + pad * 6.5)
    if right_lim - left_lim < 2.0:
        right_lim = left_lim + 2.0
    ax.set_xlim(left_lim, right_lim)
    ax.axvline(0, color=PALETTE["ink"], linewidth=0.9, alpha=0.7)

    period_txt = f"2026 Quarter 1 to {model.format_quarter(latest_q)}" if base_year == 2026 else f"{base_year} to {model.format_quarter(latest_q)}"
    ax.set_xlabel(f"{market_label} percentage change (%)")
    ax.set_ylabel("")
    ax.set_title(f"Top {n} highest {market_label.lower()} changes\n({period_txt})", loc="left", pad=10, fontsize=10.5)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def make_town_compare_chart(series_df, value_col, flat_type_code, town1, town2="",
                            base_year=2020, start_year=2020, market_label="Rental", use_index=False):
    """Compare one town (or two towns) against the Singapore median over time."""
    fig, ax = plt.subplots(figsize=(9.2, 4.1))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    start_q = str(start_year) + "-Q1"
    ft_name = FLAT_NAMES[flat_type_code]
    plotted = False

    def _to_index(df_sub, col):
        vals = df_sub[col].astype(float).copy()
        if not use_index:
            return vals
        if base_year == 2026:
            base_vals = df_sub[df_sub["quarter"] == "2026-Q1"][col]
        else:
            base_vals = df_sub[df_sub["quarter"].str.slice(0, 4) == str(base_year)][col]
        if len(base_vals) > 0 and float(base_vals.mean()) != 0:
            return vals / float(base_vals.mean()) * 100.0
        return vals

    # Singapore median reference line
    nat = model.get_national_series(series_df, flat_type_code, value_col)
    nat = nat[nat["quarter"] >= start_q].copy()
    if len(nat) > 0:
        nat["t"] = nat["quarter"].apply(model.quarter_to_num)
        ax.plot(
            nat["t"], _to_index(nat, "median"),
            label=f"Singapore median ({ft_name})",
            color=PALETTE["amber"], linestyle="--", linewidth=2.0,
        )
        plotted = True

    # First town (solid olive)
    sub1 = series_df.query("town == @town1 and flat_type == @flat_type_code").copy()
    sub1 = sub1[sub1["quarter"] >= start_q].sort_values("quarter")
    if len(sub1) > 0:
        sub1["t"] = sub1["quarter"].apply(model.quarter_to_num)
        ax.plot(
            sub1["t"], _to_index(sub1, value_col),
            label=f"{town1} ({ft_name})",
            color=PALETTE["olive"], linewidth=2.8, marker="o", markersize=4.0,
        )
        plotted = True

    # Optional second town (solid bright navy)
    if town2 != "":
        sub2 = series_df.query("town == @town2 and flat_type == @flat_type_code").copy()
        sub2 = sub2[sub2["quarter"] >= start_q].sort_values("quarter")
        if len(sub2) > 0:
            sub2["t"] = sub2["quarter"].apply(model.quarter_to_num)
            ax.plot(
                sub2["t"], _to_index(sub2, value_col),
                label=f"{town2} ({ft_name})",
                color=PALETTE["navy_bright"], linewidth=2.8, marker="s", markersize=4.0,
            )
            plotted = True

    if not plotted:
        ax.text(0.5, 0.5, "Not enough quarterly data for this town and flat type.", ha="center", va="center", transform=ax.transAxes)
    else:
        ax.axvspan(2022, 2024, color="#EAEFE3", alpha=0.72, zorder=0)
        if base_year == 2026:
            ax.axvline(2026, color=PALETTE["navy"], linestyle=":", linewidth=1.2, alpha=0.8)
        else:
            ax.axvline(base_year, color=PALETTE["navy"], linestyle=":", linewidth=1.2, alpha=0.8)
        _quarter_ticks(ax, start_year, 2026)

    if use_index:
        base_txt = "2026 Quarter 1 = 100" if base_year == 2026 else f"{base_year} average = 100"
        ax.set_ylabel(f"Index ({base_txt})")
    elif market_label.lower() == "resale":
        ax.set_ylabel("Median resale price (Singapore dollars)")
        ax.yaxis.set_major_formatter(_dollar_formatter())
    else:
        ax.set_ylabel("Median monthly rent (Singapore dollars)")
        ax.yaxis.set_major_formatter(_dollar_formatter())

    unit_word = "resale price" if market_label.lower() == "resale" else "monthly rent"
    if town2 != "":
        title = f"{town1} versus {town2}: quarterly median {ft_name} {unit_word}"
    else:
        title = f"{town1}: quarterly median {ft_name} {unit_word}"
    ax.set_xlabel("Year")
    ax.set_title(title, loc="left", pad=10, fontsize=10.5)
    ax.legend(fontsize=8.3, loc="upper left", frameon=True, facecolor=CARD_WHITE, edgecolor="#E0DBD0")
    ax.grid(axis="y", linestyle="--", alpha=0.55)
    ax.grid(axis="x", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def make_trend_chart(series_df, flat_types, base_year=2020, start_year=2020,
                     extra_towns=None, use_index=False, value_col="median_rent", market_label="Rental"):
    fig, ax = plt.subplots(figsize=(9.5, 4.1))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    start_q = str(start_year) + "-Q1"
    for ft in flat_types:
        nat = model.get_national_series(series_df, ft, value_col)
        nat = nat[nat["quarter"] >= start_q].copy()
        if len(nat) == 0:
            continue
        nat["t"] = nat["quarter"].apply(model.quarter_to_num)
        vals = nat["median"].astype(float).copy()
        if use_index:
            if base_year == 2026:
                base_vals = nat[nat["quarter"] == "2026-Q1"]["median"]
            else:
                base_vals = nat[nat["quarter"].str.slice(0, 4) == str(base_year)]["median"]
            if len(base_vals) > 0 and float(base_vals.mean()) != 0:
                vals = vals / float(base_vals.mean()) * 100.0
        label = "Singapore median - " + FLAT_NAMES[ft]
        ax.plot(nat["t"], vals, label=label, color=FLAT_COLOURS[FLAT_NAMES[ft]], linewidth=2.4)

    if extra_towns is not None and len(extra_towns) > 0:
        town_ft = flat_types[0]
        extra_colours = [PALETTE["navy"], PALETTE["olive_bright"], PALETTE["teal"], "#334155"]
        for i in range(len(extra_towns)):
            t_name = extra_towns[i]
            sub = series_df.query("town == @t_name and flat_type == @town_ft").copy()
            sub = sub[sub["quarter"] >= start_q].sort_values("quarter")
            if len(sub) > 0:
                sub["t"] = sub["quarter"].apply(model.quarter_to_num)
                vals = sub[value_col].astype(float).copy()
                if use_index:
                    if base_year == 2026:
                        base_vals = sub[sub["quarter"] == "2026-Q1"][value_col]
                    else:
                        base_vals = sub[sub["quarter"].str.slice(0, 4) == str(base_year)][value_col]
                    if len(base_vals) > 0 and float(base_vals.mean()) != 0:
                        vals = vals / float(base_vals.mean()) * 100.0
                ax.plot(
                    sub["t"], vals, label=t_name + " (" + FLAT_NAMES[town_ft] + ")",
                    color=extra_colours[i % len(extra_colours)], linestyle="--", linewidth=2.0,
                )

    # Shade 2022 to 2023 surge band
    ax.axvspan(2022, 2024, color="#EAEFE3", alpha=0.75, zorder=0)
    ax.axvline(2022, color=PALETTE["olive"], linestyle=":", linewidth=1.0, alpha=0.8)
    ax.axvline(2024, color=PALETTE["olive"], linestyle=":", linewidth=1.0, alpha=0.8)
    _quarter_ticks(ax, start_year, 2026)

    ax.set_xlabel("Year")
    if use_index:
        base_txt = "2026 Quarter 1 = 100" if base_year == 2026 else f"{base_year} average = 100"
        ax.set_ylabel(f"Index ({base_txt})")
    elif market_label.lower() == "resale":
        ax.set_ylabel("Median resale price (Singapore dollars)")
        ax.yaxis.set_major_formatter(_dollar_formatter())
    else:
        ax.set_ylabel("Median monthly rent (Singapore dollars)")
        ax.yaxis.set_major_formatter(_dollar_formatter())

    noun = "resale price" if market_label.lower() == "resale" else "monthly rent"
    ax.set_title(
        f"Quarterly median Housing and Development Board {noun} ({start_year} to 2026)\nShaded area: 2022 to 2023 surge period",
        loc="left", pad=10, fontsize=10.5,
    )
    ax.legend(fontsize=8.0, loc="upper left", frameon=True, facecolor=CARD_WHITE, edgecolor="#E0DBD0", ncol=2)
    ax.grid(axis="y", linestyle="--", alpha=0.55)
    ax.grid(axis="x", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def make_driver_scatter(driver_df, col_name, base_year, flat_filter="ALL", market_label="Rental"):
    sub = driver_df.copy()
    if flat_filter != "ALL":
        sub = sub[sub["flat_type"] == flat_filter].copy()
    sub = sub[sub[col_name].notnull()].copy()
    sub["Flat type"] = sub["flat_type"].map(FLAT_NAMES)

    corr_val = model.calc_corr_within(driver_df, col_name)

    fig, ax = plt.subplots(figsize=(6.6, 4.3))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    if len(sub) > 0:
        sns.scatterplot(
            data=sub, x=col_name, y="growth", hue="Flat type",
            palette=FLAT_COLOURS, s=68, edgecolor=CARD_WHITE, linewidth=0.7, ax=ax,
        )
        if len(sub) >= 3:
            slope, intercept = model.fit_line(sub[col_name], sub["growth"])
            xs = np.linspace(sub[col_name].min(), sub[col_name].max(), 40)
            ax.plot(xs, slope * xs + intercept, color=PALETTE["navy"], linewidth=1.8, linestyle="--")
        ax.legend(fontsize=8.0, title="", frameon=True, facecolor=CARD_WHITE, edgecolor="#E0DBD0")
    else:
        ax.text(0.5, 0.5, "Not enough data points for this factor.", ha="center", va="center", transform=ax.transAxes)

    if col_name == "base":
        ax.xaxis.set_major_formatter(_dollar_formatter())
    elif col_name == "total_dwelling_units":
        ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, pos: f"{x:,.0f}"))

    xlabel_txt = _driver_title(col_name, market_label)
    ax.set_xlabel(xlabel_txt, fontsize=9.0)
    y_period = "2026 Quarter 1 to latest 2026" if base_year == 2026 else f"{base_year} to 2026"
    ax.set_ylabel(f"{market_label} change, {y_period} (%)")

    if corr_val is not None:
        title = f"{_wrap_label(xlabel_txt, 54)}\nPearson correlation coefficient = {corr_val:+.2f}"
    else:
        title = _wrap_label(xlabel_txt, 54)
    ax.set_title(title, loc="left", pad=10, fontsize=9.8)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def make_driver_corr_chart(driver_df, market_label="Rental"):
    rows = []
    for k in model.DRIVER_KEYS:
        val = model.calc_corr_within(driver_df, k)
        if val is not None:
            rows.append({
                "driver": _wrap_label(_driver_title(k, market_label), 32),
                "corr": val,
            })

    fig, ax = plt.subplots(figsize=(6.8, max(4.3, 0.58 * len(rows) + 1.0)))
    fig.patch.set_facecolor(CARD_WHITE)
    ax.set_facecolor(CARD_WHITE)

    if len(rows) == 0:
        ax.text(0.5, 0.5, "Not enough data to calculate correlations.", ha="center", va="center", transform=ax.transAxes)
        fig.tight_layout()
        return fig

    cr = pd.DataFrame(rows).sort_values("corr", ascending=True).reset_index(drop=True)
    colours = [PALETTE["navy_bright"] if v < 0 else PALETTE["olive"] for v in cr["corr"]]

    ax.barh(cr["driver"], cr["corr"], color=colours, height=0.62)
    ax.axvline(0, color=PALETTE["ink"], linewidth=1.0)
    for i in range(len(cr)):
        val = float(cr.iloc[i]["corr"])
        if val >= 0:
            ax.text(val + 0.03, i, f"{val:+.2f}", va="center", ha="left", fontsize=8.5, fontweight="bold")
        else:
            ax.text(val - 0.03, i, f"{val:+.2f}", va="center", ha="right", fontsize=8.5, fontweight="bold")

    ax.set_xlim(-1.12, 1.12)
    ax.tick_params(axis="y", labelsize=8.0)
    ax.set_xlabel("Pearson correlation coefficient (within each flat type)")
    ax.set_ylabel("")
    ax.set_title(f"All factors versus {market_label.lower()} percentage change", loc="left", pad=10, fontsize=10.2)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax)
    fig.tight_layout()
    return fig


def run_question_1(base_year=2020):
    set_chart_style()
    tables = load_tables()
    quarterly = tables["quarterly"]
    latest_qs = model.get_latest_quarters(quarterly)
    period_label = model.get_period_label(quarterly, base_year)

    g = model.get_all_growth(quarterly, base_year, value_col="median_rent")
    g["flat_label"] = g["flat_type"].map(FLAT_NAMES)
    g["label"] = g["town"] + " - " + g["flat_label"]

    print(f"\nQUESTION 1: Rental growth ({period_label})")
    print(f"Pairs compared: {len(g)} (range: {g['growth'].min():+.1f}% to {g['growth'].max():+.1f}%)\n")
    print("Top 5 highest:")
    print(g[["town", "flat_label", "base", "latest", "growth"]].head(5))
    print("\nLowest 3:")
    print(g[["town", "flat_label", "base", "latest", "growth"]].tail(3))

    out_tbl = pd.DataFrame({
        "rank": list(range(1, len(g) + 1)),
        "town": g["town"],
        "flat_type": g["flat_type"],
        "base_average": np.round(g["base"], 0).astype(int),
        "latest_average": np.round(g["latest"], 0).astype(int),
        "growth_percent": np.round(g["growth"], 1),
    })
    out_tbl.to_csv(TABLES + f"rent_growth_{base_year}.csv", index=False)

    save_chart(make_fastest_bar_chart(g, base_year, latest_qs[-1], 12, "Rental"), f"q1_fastest_pairs_{base_year}.png")

    g4 = g[g["flat_type"] == "4-RM"]
    val_dict = {}
    for i, row in g4.iterrows():
        val_dict[row["town"]] = row["growth"]
    fig_map, ax_map = plt.subplots(figsize=(9, 5.8))
    draw_town_map(
        ax_map, fig_map, tables["outline"], tables["towns"], val_dict,
        "YlOrRd", f"4-Room rental growth, {period_label} (%)",
        f"Where 4-Room rents rose fastest ({period_label})",
        label_towns=list(g4.head(3)["town"]),
    )
    save_chart(fig_map, f"q1_growth_map_4room_{base_year}.png")

    save_chart(
        make_trend_chart(quarterly, model.GROWTH_TYPES, base_year, start_year=2020, value_col="median_rent", market_label="Rental"),
        "q1_national_trend.png",
    )

    driver_df = model.build_driver_table(tables, base_year, market="rent")
    save_chart(make_driver_scatter(driver_df, "km_to_cbd", base_year, "ALL", "Rental"), f"q1_driver_distance_{base_year}.png")
    save_chart(make_driver_corr_chart(driver_df, "Rental"), f"q1_driver_correlations_{base_year}.png")

    corr_rows = []
    print("\nPearson correlation coefficients (within flat type):")
    for k in model.DRIVER_KEYS:
        corr_val = model.calc_corr_within(driver_df, k)
        label_txt = _driver_title(k, "Rental")
        if corr_val is not None:
            print(f"  {label_txt}: {corr_val:+.3f}")
            corr_rows.append({"factor": label_txt, "pearson_correlation_coefficient": np.round(corr_val, 3)})
    pd.DataFrame(corr_rows).to_csv(TABLES + f"driver_correlations_{base_year}.csv", index=False)


if __name__ == "__main__":
    BASE_YEAR = 2020
    run_question_1(BASE_YEAR)
