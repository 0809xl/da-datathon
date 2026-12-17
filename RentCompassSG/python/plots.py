# All Matplotlib and Seaborn charts used in the Streamlit app
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd
import seaborn as sns

import helpers as h
import model


def new_figure(width, height):
    sns.set_theme(style="whitegrid")
    fig, ax = plt.subplots(figsize=(width, height))
    fig.patch.set_facecolor(h.CARD_WHITE)
    ax.set_facecolor(h.CARD_WHITE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    return fig, ax


def pick_step(span):
    # Pick a clean round gap so axis labels never crowd together
    choices = [1, 2, 5, 10, 20, 50, 100, 250, 500, 1000, 2000, 5000, 10000, 25000, 50000, 100000, 200000, 500000]
    target = span / 4
    for step in choices:
        if step >= target:
            return step
    return choices[-1]


def set_dollar_ticks(ax, which, lo, hi, prefix="S$"):
    step = pick_step(hi - lo)
    start = np.ceil(lo / step) * step
    ticks = np.arange(start, hi + step * 0.01, step)
    labels = [f"{prefix}{int(np.round(t)):,}" for t in ticks]
    if which == "x":
        ax.xaxis.set_major_locator(ticker.MultipleLocator(step))
        ax.set_xticks(ticks)
        ax.set_xticklabels(labels, fontsize=8.5)
    else:
        ax.yaxis.set_major_locator(ticker.MultipleLocator(step))
        ax.set_yticks(ticks)
        ax.set_yticklabels(labels, fontsize=8.5)


def set_year_ticks(ax, start_year, end_year):
    years = list(range(int(start_year), int(end_year) + 1))
    if len(years) > 8:
        years = list(range(int(end_year), int(start_year) - 1, -2))[::-1]
    ax.set_xticks(years)
    ax.set_xticklabels([str(y) for y in years])


def to_index(df, col, base_year):
    vals = df[col].astype(float).copy()
    if base_year == 2026:
        base = df[df["quarter"] == "2026-Q1"][col]
    else:
        base = df[df["quarter"].str.slice(0, 4) == str(base_year)][col]
    if len(base) > 0 and float(base.mean()) != 0:
        return vals / float(base.mean()) * 100
    return vals


def breakdown_chart(result, hub_label):
    fits = result["eligible"]
    top = fits.head(10).copy()
    best, cheap = result["best"], result["cheap"]
    if cheap is not None and cheap["town"] not in list(top["town"]):
        top = pd.concat([top, fits[fits["town"] == cheap["town"]]], ignore_index=True)

    # Reverse so rank 1 sits at the top
    top = top.iloc[::-1].reset_index(drop=True)
    names = list(top["town"])
    rent = np.array(top["rent"])
    fare = np.array(top["fare"])
    time_c = np.array(top["time"])
    car = np.array(top["fixed"])
    has_car = float(np.sum(car)) > 0

    fig, ax = new_figure(9.4, max(4.2, 0.40 * len(names) + 1.5))
    fare_lbl = "Fuel and parking" if has_car else "Fares"
    ax.barh(names, rent, color=h.OFF_BLACK, label="Rent", height=0.64)
    ax.barh(names, fare, left=rent, color=h.APRICOT, label=fare_lbl, height=0.64)
    ax.barh(names, time_c, left=rent + fare, color=h.SAPPHIRE, label="Travel time", height=0.64)
    if has_car:
        ax.barh(names, car, left=rent + fare + time_c, color=h.GREY, label="Car ownership", height=0.64)

    totals = rent + fare + time_c + car
    hi = float(np.max(totals)) * 1.42
    for i in range(len(names)):
        tag, col, wt = "", h.OFF_BLACK, "normal"
        if best is not None and names[i] == best["town"]:
            tag, col, wt = "  best value", h.SAPPHIRE_DARK, "bold"
        elif cheap is not None and names[i] == cheap["town"]:
            tag, col, wt = "  cheapest rent", h.APRICOT_DARK, "bold"
        ax.text(totals[i] + hi * 0.012, i, h.money(totals[i]) + tag, va="center", fontsize=8.5, color=col, fontweight=wt)

    # Extra room at top keeps the legend above all bars
    ax.set_ylim(-0.6, len(names) + 0.9)
    ax.set_xlim(0, hi)
    set_dollar_ticks(ax, "x", 0, hi)
    ax.set_xlabel("Monthly cost (Singapore dollars)")
    ax.set_title("True monthly cost for " + hub_label, loc="left", fontweight="bold")
    ax.legend(loc="upper left", ncol=4, frameon=False, fontsize=8.5)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def workplace_chart(ans_df):
    a = ans_df[ans_df["best_cost"].notnull()].sort_values("saving").reset_index(drop=True)
    y = np.arange(len(a))
    span = max(300.0, float(a["cheap_cost"].max() - a["best_cost"].min()))
    pad = max(24.0, span * 0.04)

    fig, ax = new_figure(10.6, 5.2)
    for i in range(len(a)):
        r = a.iloc[i]
        ax.plot([r["best_cost"], r["cheap_cost"]], [i, i], color="#C5C0B6", linewidth=3.4)
        if r["saving"] > 0:
            note = f"{r['best_town']}: save {h.money(r['saving'])} versus {r['cheap_town']}"
        else:
            note = f"{r['best_town']}: cheapest is also best"
        ax.text(max(r["best_cost"], r["cheap_cost"]) + pad, i, note, va="center", fontsize=9.2, color=h.OFF_BLACK)

    ax.scatter(a["cheap_cost"], y, color=h.APRICOT, edgecolors=h.APRICOT_DARK, linewidth=1.3, s=135, label="Cheapest-rent town", zorder=3)
    ax.scatter(a["best_cost"], y, color=h.SAPPHIRE, edgecolors=h.SAPPHIRE_DARK, linewidth=1.0, s=135, label="Best-value town", zorder=4)

    lo = float(a["best_cost"].min()) - max(80.0, span * 0.14)
    hi = float(a["cheap_cost"].max()) + max(720.0, span * 1.15)
    ax.set_yticks(y)
    ax.set_yticklabels(list(a["workplace"]), fontsize=9.8)
    ax.set_ylim(-0.7, len(a) + 0.6)
    ax.set_xlim(lo, hi)
    set_dollar_ticks(ax, "x", lo, hi)
    ax.set_xlabel("True monthly cost (Singapore dollars)")
    ax.set_title("Best-value versus cheapest-rent town by workplace", loc="left", fontweight="bold")
    ax.legend(loc="upper left", ncol=2, frameon=False, fontsize=9.0)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def fastest_bar_chart(growth_df, base_year, latest_q, market_label):
    top = growth_df.head(12).sort_values("growth").reset_index(drop=True)
    n = len(top)
    colours = []
    for i in range(n):
        if i == n - 1:
            colours.append(h.APRICOT_DARK)
        elif i >= n - 3:
            colours.append(h.APRICOT)
        else:
            colours.append(h.SAPPHIRE_LIGHT)

    fig, ax = new_figure(6.8, max(3.9, 0.36 * n + 1.2))
    ax.barh(top["label"], top["growth"], color=colours, height=0.66)

    g_min, g_max = float(top["growth"].min()), float(top["growth"].max())
    pad = max(0.8, (max(g_max, 0.0) - min(g_min, 0.0)) * 0.03)
    for i in range(n):
        val = float(top.iloc[i]["growth"])
        wt = "bold" if i >= n - 3 else "normal"
        if val >= 0:
            ax.text(val + pad, i, f"{val:+.1f}%", va="center", ha="left", fontsize=8.5, fontweight=wt)
        else:
            ax.text(val - pad, i, f"{val:+.1f}%", va="center", ha="right", fontsize=8.5, fontweight=wt)

    lo, hi = min(0.0, g_min - pad * 6.5), max(0.0, g_max + pad * 6.5)
    if hi - lo < 2.0:
        hi = lo + 2.0
    ax.set_xlim(lo, hi)
    ax.xaxis.set_major_locator(ticker.MultipleLocator(pick_step(hi - lo)))
    ax.axvline(0, color=h.OFF_BLACK, linewidth=0.9)

    period = f"2026 Quarter 1 to {model.format_quarter(latest_q)}" if base_year == 2026 else f"{base_year} to {model.format_quarter(latest_q)}"
    ax.set_xlabel(f"{market_label} percentage change (%)")
    ax.set_title(f"Top {n} highest {market_label.lower()} changes\n({period})", loc="left", fontweight="bold", fontsize=10.2)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def town_compare_chart(series_df, val_col, ft, town1, town2, base_year, market_label, use_index):
    fig, ax = new_figure(10.4, 4.7)
    ft_name = h.FLAT_NAMES[ft]
    start_q = "2020-Q1"

    nat = model.get_national_series(series_df, ft, val_col)
    nat = nat[nat["quarter"] >= start_q].copy()
    if len(nat) > 0:
        nat["t"] = nat["quarter"].apply(model.quarter_to_num)
        y_nat = to_index(nat, "median", base_year) if use_index else nat["median"]
        ax.plot(nat["t"], y_nat, label=f"Singapore median ({ft_name})", color=h.APRICOT_MID, linestyle="--", linewidth=2.0)

    picks = [(town1, h.SAPPHIRE, "o")]
    if town2 != "":
        picks.append((town2, h.OFF_BLACK, "s"))

    for t_name, colour, mk in picks:
        sub = series_df.query("town == @t_name and flat_type == @ft").copy()
        sub = sub[sub["quarter"] >= start_q].sort_values("quarter")
        if len(sub) > 0:
            sub["t"] = sub["quarter"].apply(model.quarter_to_num)
            yv = to_index(sub, val_col, base_year) if use_index else sub[val_col]
            ax.plot(sub["t"], yv, label=f"{t_name} ({ft_name})", color=colour, linewidth=2.6, marker=mk, markersize=4)

    ax.axvspan(2022, 2024, color="#F6EBE3", alpha=0.8, zorder=0)
    set_year_ticks(ax, 2020, 2026)

    if use_index:
        base_txt = "2026 Quarter 1 = 100" if base_year == 2026 else f"{base_year} average = 100"
        ax.set_ylabel(f"Index ({base_txt})")
    else:
        y_lo, y_hi = ax.get_ylim()
        set_dollar_ticks(ax, "y", y_lo, y_hi)
        ax.set_ylabel("Median resale price (Singapore dollars)" if market_label == "Resale" else "Median monthly rent (Singapore dollars)")

    noun = "resale price" if market_label == "Resale" else "monthly rent"
    title = f"{town1} versus {town2}: quarterly median {ft_name} {noun}" if town2 != "" else f"{town1}: quarterly median {ft_name} {noun}"
    ax.set_xlabel("Year")
    ax.set_title(title, loc="left", fontweight="bold", fontsize=10.5)
    ax.legend(loc="upper left", fontsize=8.4)
    ax.grid(axis="y", linestyle="--", alpha=0.55)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    return fig


def trend_chart(series_df, flat_types, base_year, start_year, extra_towns, use_index, val_col, market_label):
    fig, ax = new_figure(9.4, 4.1)
    start_q = str(start_year) + "-Q1"

    for ft in flat_types:
        nat = model.get_national_series(series_df, ft, val_col)
        nat = nat[nat["quarter"] >= start_q].copy()
        if len(nat) > 0:
            nat["t"] = nat["quarter"].apply(model.quarter_to_num)
            yv = to_index(nat, "median", base_year) if use_index else nat["median"]
            ax.plot(nat["t"], yv, label="Singapore median - " + h.FLAT_NAMES[ft], color=h.FLAT_COLOURS[h.FLAT_NAMES[ft]], linewidth=2.3)

    extras = [h.SAPPHIRE, h.OFF_BLACK, h.APRICOT_DARK, h.SAPPHIRE_LIGHT]
    for i in range(len(extra_towns)):
        t_name = extra_towns[i]
        ft0 = flat_types[0]
        sub = series_df.query("town == @t_name and flat_type == @ft0").copy()
        sub = sub[sub["quarter"] >= start_q].sort_values("quarter")
        if len(sub) > 0:
            sub["t"] = sub["quarter"].apply(model.quarter_to_num)
            yv = to_index(sub, val_col, base_year) if use_index else sub[val_col]
            ax.plot(sub["t"], yv, label=f"{t_name} ({h.FLAT_NAMES[ft0]})", color=extras[i % 4], linestyle="--", linewidth=2.0)

    ax.axvspan(2022, 2024, color="#F6EBE3", alpha=0.8, zorder=0)
    set_year_ticks(ax, start_year, 2026)

    if use_index:
        base_txt = "2026 Quarter 1 = 100" if base_year == 2026 else f"{base_year} average = 100"
        ax.set_ylabel(f"Index ({base_txt})")
    else:
        y_lo, y_hi = ax.get_ylim()
        set_dollar_ticks(ax, "y", y_lo, y_hi)
        ax.set_ylabel("Median resale price (Singapore dollars)" if market_label == "Resale" else "Median monthly rent (Singapore dollars)")

    noun = "resale price" if market_label == "Resale" else "monthly rent"
    ax.set_xlabel("Year")
    ax.set_title(f"Quarterly median Housing and Development Board {noun} ({start_year} to 2026)\nShaded area: 2022 to 2023 surge period", loc="left", fontweight="bold", fontsize=10.2)
    ax.legend(loc="upper left", fontsize=7.8, ncol=2)
    ax.grid(axis="y", linestyle="--", alpha=0.55)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    return fig


def driver_scatter_chart(driver_df, col, base_year, flat_filter, market, market_label):
    sub = driver_df.copy()
    if flat_filter != "ALL":
        sub = sub[sub["flat_type"] == flat_filter].copy()
    sub = sub[sub[col].notnull()].copy()
    sub["Flat type"] = sub["flat_type"].apply(lambda x: h.FLAT_NAMES[x])

    corr = model.calc_corr_within(driver_df, col)
    fig, ax = new_figure(6.5, 4.3)
    if len(sub) > 0:
        sns.scatterplot(data=sub, x=col, y="growth", hue="Flat type", palette=h.FLAT_COLOURS, s=65, ax=ax)
        if len(sub) >= 3:
            slope, intercept = model.fit_line(sub[col], sub["growth"])
            xs = np.linspace(sub[col].min(), sub[col].max(), 40)
            ax.plot(xs, slope * xs + intercept, color=h.OFF_BLACK, linewidth=1.7, linestyle="--")
        ax.legend(fontsize=8.0, title="")

    if col == "base" and len(sub) > 0:
        set_dollar_ticks(ax, "x", float(sub[col].min()), float(sub[col].max()), prefix="S$")
    elif col == "total_dwelling_units" and len(sub) > 0:
        set_dollar_ticks(ax, "x", float(sub[col].min()), float(sub[col].max()), prefix="")

    lbl = h.driver_text(col, market, one_line=True)
    ax.set_xlabel(lbl, fontsize=9.0)
    period = "2026 Quarter 1 to latest 2026" if base_year == 2026 else f"{base_year} to 2026"
    ax.set_ylabel(f"{market_label} change, {period} (%)")
    short_title = h.driver_text(col, market, one_line=False).replace("\n", " ")
    if corr is not None:
        ax.set_title(f"{short_title}\nPearson correlation coefficient = {corr:+.2f}", loc="left", fontweight="bold", fontsize=9.2)
    else:
        ax.set_title(short_title, loc="left", fontweight="bold", fontsize=9.2)
    fig.tight_layout()
    return fig


def driver_corr_chart(driver_df, market, market_label):
    rows = []
    for k in model.DRIVER_KEYS:
        val = model.calc_corr_within(driver_df, k)
        if val is not None:
            rows.append({"driver": h.driver_text(k, market, one_line=False), "corr": val})

    fig, ax = new_figure(6.8, max(4.3, 0.56 * len(rows) + 1.0))
    cr = pd.DataFrame(rows).sort_values("corr").reset_index(drop=True)
    colours = [h.SAPPHIRE if v < 0 else h.APRICOT for v in cr["corr"]]

    ax.barh(cr["driver"], cr["corr"], color=colours, height=0.62)
    ax.axvline(0, color=h.OFF_BLACK, linewidth=1.0)
    for i in range(len(cr)):
        val = float(cr.iloc[i]["corr"])
        if val >= 0:
            ax.text(val + 0.03, i, f"{val:+.2f}", va="center", ha="left", fontsize=8.5, fontweight="bold")
        else:
            ax.text(val - 0.03, i, f"{val:+.2f}", va="center", ha="right", fontsize=8.5, fontweight="bold")

    ax.set_xlim(-1.12, 1.12)
    ax.set_xticks([-1.0, -0.5, 0.0, 0.5, 1.0])
    ax.tick_params(axis="y", labelsize=8.0)
    ax.set_xlabel("Pearson correlation coefficient (within each flat type)")
    ax.set_title(f"All factors versus {market_label.lower()} percentage change", loc="left", fontweight="bold", fontsize=10.2)
    ax.grid(axis="x", linestyle="--", alpha=0.55)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig
