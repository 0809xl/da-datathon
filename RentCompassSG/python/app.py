# D6-Datathon Streamlit app (Team Parallax)
import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

import helpers as h
import model
import plots

st.set_page_config(
    page_title="D6-Datathon",
    page_icon="assets/parallax_favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Load external stylesheet
st.markdown("<style>" + open("style.css").read() + "</style>", unsafe_allow_html=True)


def card(label, value, note, tone=""):
    return f'<div class="card {tone}"><div class="card-top">{label}</div><div class="card-val">{value}</div><div class="card-note">{note}</div></div>'


def note_bar(tag, text, tone=""):
    st.markdown(f'<div class="note-bar {tone}"><span class="note-tag">{tag}</span>{text}</div>', unsafe_allow_html=True)


def show_plot(fig):
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def show_table(df, key, page_size=100, wrap=False):
    # Only allow sorting ascending/descending and scrolling sideways
    cols = list(df.columns)
    c1, c2 = st.columns([1.8, 1.2])
    sort_col = c1.selectbox("Sort by column", cols, key=key + "_col")
    order = c2.radio("Sort order", ["Ascending", "Descending"], horizontal=True, key=key + "_ord")
    sorted_df = df.sort_values(sort_col, ascending=(order == "Ascending"), na_position="last")

    total = len(sorted_df)
    if total > page_size:
        pages = int(np.ceil(total / page_size))
        p_col, info_col = st.columns([1, 3])
        page = int(p_col.number_input("Page", min_value=1, max_value=pages, value=1, step=1, key=key + "_pg"))
        start = (page - 1) * page_size
        end = min(total, start + page_size)
        info_col.markdown(f"<p class='hint' style='margin-top:34px;'>Showing rows {start + 1:,} to {end:,} of {total:,} (page {page} of {pages}).</p>", unsafe_allow_html=True)
        sorted_df = sorted_df.iloc[start:end]

    st.markdown(h.table_to_html(sorted_df, wrap=wrap), unsafe_allow_html=True)


def town_status(row):
    if row["missing"] == "rent":
        return "Too few rentals"
    if row["missing"] == "route":
        return "No route"
    if row["ok_budget"] == False:
        return "Over limit by " + h.money(row["over"])
    if row["ok_time"] == False:
        return "Too far"
    return "Fits"


# Load all cleaned tables
tables = h.load_data()
workplaces = tables["workplaces"]
towns = tables["towns"]
outline = tables["outline"]

# Build label lookups for dropdowns
hub_labels, label_to_hub, hub_to_label = [], {}, {}
for i, r in workplaces.iterrows():
    hub_labels.append(r["label"])
    label_to_hub[r["label"]] = r["workplace"]
    hub_to_label[r["workplace"]] = r["label"]

home_labels = list(h.HOME_NAMES.values())
label_to_home = {}
for code, name in h.HOME_NAMES.items():
    label_to_home[name] = code

ft_labels = ["All flat types"] + list(h.FLAT_NAMES.values())
label_to_ft = {"All flat types": "ALL"}
for code, name in h.FLAT_NAMES.items():
    label_to_ft[name] = code

# Starting values stored in session state
_, start_pay = model.get_income_for_age(tables, 27)
defaults = {
    "age": 27, "last_age": 27,
    "household": "Solo (1 earner)", "last_household": "Solo (1 earner)",
    "hub_label": hub_to_label["Raffles Place"], "hub2_label": "None",
    "income": start_pay, "share": 30, "home_label": h.HOME_NAMES["ROOM"],
    "mode_label": "Public transport", "days": 5, "time_value": 50,
    "max_min": 90, "car_km": 0.30, "car_fixed": 1500, "room_div": 3.0, "min_n": 20,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Page header and logo
st.image("assets/parallax_logo.png", width=230)
total_rent = int(tables["rent_approvals"]["approvals"].sum())
total_resale = int(tables["resale_yearly"]["sales"].sum())
total_homes = int(towns["total_dwelling_units"].sum())

st.markdown(f"""
<div class="hero">
    <div class="hero-tag">D6-Datathon &nbsp;&middot;&nbsp; Singapore Housing and Development Board Analysis &nbsp;&middot;&nbsp; 2020 to 2026</div>
    <h1 class="hero-title">Where House Costs Rose the Fastest and Value for Money</h1>
    <p class="hero-sub">Compare real Housing and Development Board rents, resale prices, and OneMap commutes across 27 towns to find the lowest true monthly cost. All amounts are in Singapore dollars.</p>
    <div class="stat-strip">
        <div class="stat-item"><b>2020 to 2026</b><span>Quarterly Medians</span></div>
        <div class="stat-item blue"><b>{total_rent:,}</b><span>Rental Approvals</span></div>
        <div class="stat-item"><b>{total_resale:,}</b><span>Resale Transactions</span></div>
        <div class="stat-item blue"><b>{total_homes:,}</b><span>Residential Homes</span></div>
    </div>
</div>""", unsafe_allow_html=True)

tab_value, tab_growth, tab_data = st.tabs([
    "Best Value and Map",
    "Rental and Resale Growth",
    "Data and Method",
])


# Tab 1: Best Value and Map
with tab_value:
    with st.container(border=True):
        a_col, h_col = st.columns([2.2, 1.3])
        age = a_col.slider("Your age (years)", 15, 75, key="age")
        household = h_col.radio("Household size", ["Solo (1 earner)", "Couple (2 earners)"], horizontal=True, key="household")
        band, band_pay = model.get_income_for_age(tables, age)

        # Update default income and home when age or household size changes
        if age != st.session_state["last_age"] or household != st.session_state["last_household"]:
            mult = 2 if household == "Couple (2 earners)" else 1
            st.session_state["income"] = min(16000, band_pay * mult)
            if household != st.session_state["last_household"]:
                if household == "Couple (2 earners)":
                    st.session_state["home_label"] = h.HOME_NAMES["3-ROOM"]
                    if st.session_state["hub2_label"] == "None":
                        cbd_lbl = hub_to_label["Raffles Place"]
                        st.session_state["hub2_label"] = cbd_lbl if st.session_state["hub_label"] == "Tampines" else "Tampines"
                else:
                    st.session_state["home_label"] = h.HOME_NAMES["ROOM"]
                    st.session_state["hub2_label"] = "None"
            st.session_state["last_age"] = age
            st.session_state["last_household"] = household

        pay_text = f"{h.money(band_pay)} per earner ({h.money(band_pay * 2)} combined)" if household == "Couple (2 earners)" else f"{h.money(band_pay)} per month"
        a_col.markdown(f"<p class='hint' style='margin-top:-8px;'>Ministry of Manpower 2025 median income (age band {band}, excluding employer Central Provident Fund): <b>{pay_text}</b>. Adjust your exact income below.</p>", unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns([1.35, 1.35, 1.15, 1.05])
        c1.selectbox("Workplace", hub_labels, key="hub_label")
        c2.selectbox("Partner workplace", ["None"] + hub_labels, key="hub2_label")
        c3.selectbox("Home type", home_labels, key="home_label")
        c4.radio("Transport mode", ["Public transport", "Private car"], horizontal=True, key="mode_label")

    hub = label_to_hub[st.session_state["hub_label"]]
    hub2 = "" if st.session_state["hub2_label"] == "None" else label_to_hub[st.session_state["hub2_label"]]
    home = label_to_home[st.session_state["home_label"]]
    mode = "car" if st.session_state["mode_label"] == "Private car" else "pt"

    res = model.rank_towns(
        tables, hub, hub2, st.session_state["income"], st.session_state["share"],
        home, mode, st.session_state["days"], st.session_state["time_value"],
        st.session_state["max_min"], st.session_state["car_km"],
        st.session_state["car_fixed"], st.session_state["room_div"], st.session_state["min_n"],
    )
    best, cheap = res["best"], res["cheap"]
    where = hub_to_label[hub] if hub2 == "" else hub_to_label[hub] + " and " + hub_to_label[hub2]

    if best is None:
        note_bar("No match", "Raise your rent budget, lengthen your maximum commute, or pick a smaller home below.", "apricot")
    else:
        parts = "Rent, fuel, parking, time, and car ownership" if mode == "car" else "Rent, fares, and travel time"
        cards = "".join([
            card("Best-Value Town", best["town"], f"Rank 1 of {len(res['eligible'])} fitting towns", "blue"),
            card("True Monthly Cost", h.money(best["total"]), parts),
            card("Monthly Rent", h.money(best["rent"]), f"{best['basis']} (limit {h.money(res['budget'])})", "apricot"),
            card("One-Way Commute", f"{int(np.round(best['max_min_trip']))} minutes", f"Time value: {h.money(best['time'])} per month", "dark-apricot" if best["max_min_trip"] > 50 else "blue"),
        ])
        st.markdown(f'<div class="grid-4">{cards}</div>', unsafe_allow_html=True)

        if cheap is not None and cheap["town"] != best["town"]:
            be = f" ({cheap['town']} wins only if you value time below <b>S${res['break_even']:.2f} per hour</b>)" if res["break_even"] is not None else ""
            note_bar("Key insight", f"<b>{best['town']}</b> beats the cheapest-rent town <b>{cheap['town']}</b> ({h.money(cheap['rent'])}) by <b>{h.money(res['saving'])} per month</b> once fares and commute time are counted{be}.")
        else:
            note_bar("Key insight", f"For <b>{where}</b>, <b>{best['town']}</b> has both the lowest rent and the best overall value.")

        # Build map values and plain-text tooltips
        vals, tips = {}, {}
        fare_lbl = "Fuel and parking" if mode == "car" else "Fares"
        for i, r in res["table"].iterrows():
            tn = r["town"]
            if r["missing"] == "" and r["ok_budget"] and r["ok_time"]:
                vals[tn] = float(r["total"])
                lines = [
                    f"Rank {int(r['rank'])}  |  {h.money(r['total'])} per month",
                    f"Rent: {h.money(r['rent'])}  |  {fare_lbl}: {h.money(r['fare'])}",
                    f"Travel time: {h.money(r['time'])}  |  Car: {h.money(r['fixed'])}" if mode == "car" else f"Travel time: {h.money(r['time'])}",
                    f"Commute: {int(np.round(r['max_min_trip']))} minutes one way",
                ]
                tips[tn] = "\n".join(lines)
            else:
                tips[tn] = town_status(r)

        hl = {best["town"]: [32, 32, 32, 255]}
        if cheap is not None and cheap["town"] != best["town"]:
            hl[cheap["town"]] = [184, 98, 46, 255]

        wp_row = model.get_workplace(tables, hub)
        deck, vmin, vmax = h.make_map(outline, towns, vals, tips, hl, (wp_row["lon"], wp_row["lat"], wp_row["label"]))

        st.markdown("### Interactive True-Cost Map by Town")
        st.markdown("<p class='hint'>Hover over any town for exact monthly figures. Off black outline marks the best-value town.</p>", unsafe_allow_html=True)
        m_col, cb_col = st.columns([5.0, 1.25])
        m_col.pydeck_chart(deck, width="stretch")
        cb_col.markdown(h.colorbar_html("True Cost<br/>per Month", vmin, vmax, is_money=True), unsafe_allow_html=True)

        # Full-width cost breakdown and enlarged workplace line graph
        st.write("")
        with st.container(border=True):
            show_plot(plots.breakdown_chart(res, where))

        st.write("")
        with st.container(border=True):
            wp_rows = []
            for i, wr in workplaces.iterrows():
                rw = model.rank_towns(
                    tables, wr["workplace"], "", st.session_state["income"], st.session_state["share"],
                    home, mode, st.session_state["days"], st.session_state["time_value"],
                    st.session_state["max_min"], st.session_state["car_km"],
                    st.session_state["car_fixed"], st.session_state["room_div"], st.session_state["min_n"],
                )
                if rw["best"] is not None and rw["cheap"] is not None:
                    wp_rows.append({
                        "workplace": wr["workplace"],
                        "best_town": rw["best"]["town"], "best_cost": int(np.round(rw["best"]["total"])),
                        "cheap_town": rw["cheap"]["town"], "cheap_cost": int(np.round(rw["cheap"]["total"])),
                        "saving": int(np.round(rw["saving"])),
                    })
            if len(wp_rows) > 0:
                show_plot(plots.workplace_chart(pd.DataFrame(wp_rows)))
            else:
                st.write("Adjust your budget to compare all 7 workplaces.")

    # Budget editor beside town inspector
    st.write("")
    ed_col, in_col = st.columns([1.05, 1.25])
    with ed_col:
        with st.container(border=True):
            st.markdown("### Edit Budget and Commute")
            st.markdown(f"<p class='hint'>Rent limit: <b>{h.money(res['budget'])} per month</b>  |  Time value: <b>S${res['hourly_val']:.2f} per hour</b></p>", unsafe_allow_html=True)
            e1, e2 = st.columns(2)
            e1.slider("Monthly household income (Singapore dollars)", 1500, 16000, step=10, key="income")
            e2.slider("Maximum rent share of income (%)", 10, 60, key="share")
            e3, e4 = st.columns(2)
            e3.slider("Office days per week", 1, 6, key="days")
            e4.slider("Value of commute time (% of hourly pay)", 0, 100, step=5, key="time_value")
            st.slider("Longest one-way commute (minutes)", 20, 120, step=5, key="max_min")
            if st.checkbox("More assumptions (private car, room split, sample size)"):
                x1, x2 = st.columns(2)
                x1.slider("Driving running cost (Singapore dollars per kilometre)", 0.15, 0.60, step=0.01, key="car_km")
                x2.slider("Monthly car ownership cost (Singapore dollars)", 0, 3000, step=50, key="car_fixed")
                x3, x4 = st.columns(2)
                x3.slider("Single room equals 4-Room rent divided by", 2.0, 4.0, step=0.5, key="room_div")
                x4.slider("Minimum 2026 rental approvals", 5, 100, step=5, key="min_n")

    with in_col:
        with st.container(border=True):
            st.markdown("### Inspect One Town")
            t_all = res["table"].copy()
            t_all["Status"] = t_all.apply(town_status, axis=1)
            valid_t = t_all[t_all["missing"] == ""]
            if len(valid_t) == 0:
                st.write("No towns have enough rentals for this setting.")
            else:
                names = list(valid_t["town"])
                idx = names.index(best["town"]) if (best is not None and best["town"] in names) else 0
                pick = st.selectbox("Select town", names, index=idx)
                rp = valid_t[valid_t["town"] == pick].iloc[0]
                tf = towns[towns["town"] == pick].iloc[0]

                m1, m2 = st.columns(2)
                m1.metric("Typical Monthly Rent", h.money(rp["rent"]), f"Middle 50 percent: {h.money(rp['p25'])} to {h.money(rp['p75'])}")
                m2.metric("True Monthly Cost", h.money(rp["total"]), rp["Status"])

                leg = res["legs"][pick][0]
                m3, m4 = st.columns(2)
                if mode == "pt":
                    tr_w = "transfer" if float(leg["transfers"]) == 1 else "transfers"
                    m3.metric("Public Transport Commute", f"{leg['min']:.0f} minutes", f"{leg['fastest']:.0f} to {leg['slowest']:.0f} minutes, {leg['transfers']:g} {tr_w}")
                    m4.metric("Transit Access", f"{int(tf['mrt_lrt_stations'])} train stations", f"{tf['bus_stops_per_km2']:.1f} bus stops per square kilometre")
                else:
                    m3.metric("Driving Commute", f"{leg['min']:.0f} minutes", f"{leg['km']:.1f} kilometres")
                    m4.metric("One-Way Trip Cost", f"S${leg['cost']:.2f}", f"{tf['km_to_cbd']:.1f} kilometres to centre")

                st.markdown(f"<p class='hint' style='margin-top:8px;'>Housing stock: <b>{int(tf['total_dwelling_units']):,} residential homes</b>  |  <b>{int(tf['commercial_blocks']):,} commercial blocks</b>  |  <b>{int(tf['hawker_blocks']):,} market and hawker blocks</b>  |  <b>{tf['km_to_cbd']:.1f} kilometres</b> from Central Business District</p>", unsafe_allow_html=True)

                if best is not None and pick != best["town"]:
                    diff = float(rp["total"] - best["total"])
                    word = "more" if diff >= 0 else "less"
                    note_bar("Comparison", f"<b>{pick}</b> is <b>{h.money(np.abs(diff))} per month {word}</b> than <b>{best['town']}</b> ({int(rp['rentals'])} rentals in 2026).", "apricot")
                else:
                    note_bar("Top pick", f"<b>{pick}</b> is currently rank 1 for your setup ({int(rp['rentals'])} rentals in 2026).")

    # Locked ranking table
    st.write("")
    st.markdown("### All Towns Ranked")
    st.markdown("<p class='hint'>Scroll sideways to read all columns. Only ascending and descending sorting is enabled.</p>", unsafe_allow_html=True)
    filt = st.radio("Show", ["All towns", "Fits only", "Outside limit or missing"], horizontal=True)
    disp = t_all.copy()
    if filt == "Fits only":
        disp = disp[disp["Status"] == "Fits"]
    elif filt == "Outside limit or missing":
        disp = disp[disp["Status"] != "Fits"]

    fare_col = "Fuel and parking (Singapore dollars)" if mode == "car" else "Fares (Singapore dollars)"
    rank_df = pd.DataFrame({
        "Rank": disp["rank"],
        "Town": disp["town"],
        "Rent (Singapore dollars)": disp["rent"],
        fare_col: disp["fare"],
        "Travel time (Singapore dollars)": disp["time"],
    })
    if mode == "car":
        rank_df["Car ownership (Singapore dollars)"] = disp["fixed"]
    rank_df["True monthly cost (Singapore dollars)"] = disp["total"]
    rank_df["One-way minutes"] = disp["max_min_trip"]
    rank_df["Status"] = disp["Status"]
    show_table(rank_df, key="ranked")


# Tab 2: Rental and Resale Growth
with tab_growth:
    with st.container(border=True):
        g1, g2, g3 = st.columns([1.2, 1.0, 1.45])
        market_choice = g1.radio("Housing market", ["Rental houses", "Resale houses"], horizontal=True, key="market")
        ft_label = g2.selectbox("Flat type", ft_labels, index=2, key="ft")
        map_mode = g3.radio("Map colour", ["Percentage change (base year to 2026)", "Median value (by year)"], horizontal=True, key="map_mode")

        b_col, s_col = st.columns([1.6, 1.1])
        base_year = b_col.radio("Base year (2020 to 2026)", [2020, 2021, 2022, 2023, 2024, 2025, 2026], horizontal=True, key="base_year")
        snap_year = 2026
        if map_mode == "Median value (by year)":
            snap_year = s_col.slider("Inspect map year", 2020, 2026, 2026, key="snap_year")
        elif base_year == 2026:
            s_col.markdown("<p class='hint' style='margin-top:26px;'>Base year 2026 compares 2026 Quarter 1 against the latest 2026 quarter.</p>", unsafe_allow_html=True)

    market = "resale" if market_choice == "Resale houses" else "rent"
    m_label = "Resale" if market == "resale" else "Rental"
    unit = "" if market == "resale" else " per month"
    series_df, val_col = model.get_series(tables, market)
    qs = list(series_df["quarter"].unique())
    qs.sort()
    latest_q = qs[-1]
    period = model.get_period_label(series_df, base_year)

    ft_code = label_to_ft[ft_label]
    if ft_code == "ALL":
        g = model.get_all_growth(series_df, base_year, val_col)
        if len(g) > 0:
            g["label"] = g["town"] + " - " + g["flat_type"].apply(lambda x: h.FLAT_NAMES[x])
    else:
        g = model.get_growth(series_df, ft_code, base_year, val_col)
        if len(g) > 0:
            g["label"] = g["town"]

    if len(g) == 0:
        note_bar("No data", "Not enough quarters for this selection. Choose another base year or flat type.", "apricot")
    else:
        hi_r, lo_r = g.iloc[0], g.iloc[-1]
        g_cards = "".join([
            card("Highest Growth", f"{hi_r['growth']:+.1f}%", hi_r["label"], "dark-apricot"),
            card("Lowest Growth", f"{lo_r['growth']:+.1f}%", lo_r["label"], "blue"),
            card("Pairs Compared", str(len(g)), period),
        ])
        st.markdown(f'<div class="grid-3">{g_cards}</div>', unsafe_allow_html=True)

        drv_df = model.build_driver_table(tables, base_year, market)
        top_key, top_corr = None, 0.0
        for dk in model.DRIVER_KEYS:
            cv = model.calc_corr_within(drv_df, dk)
            if cv is not None and np.abs(cv) > np.abs(top_corr):
                top_key, top_corr = dk, cv

        extra = f" Strongest linked factor: <b>{h.driver_text(top_key, market)}</b> (Pearson correlation coefficient = <b>{top_corr:+.2f}</b>)." if top_key is not None else ""
        note_bar("Key insight", f"Across {len(g)} compared {market_choice.lower()} groups ({period}), changes ranged from <b>{lo_r['growth']:+.1f}%</b> ({lo_r['label']}) to <b>{hi_r['growth']:+.1f}%</b> ({hi_r['label']}).{extra}", "apricot")

        # Compare one town or two towns
        st.write("")
        with st.container(border=True):
            st.markdown("### Compare Desired Towns")
            st.markdown("<p class='hint'>Pick one town to view its growth alone, or pick a second town to compare side by side.</p>", unsafe_allow_html=True)

            if ft_code == "ALL":
                ts = g.groupby("town")[["base", "latest", "growth"]].agg("median").reset_index()
                ts["diff"] = ts["latest"] - ts["base"]
                scope = "Median across flat types"
            else:
                ts = g[["town", "base", "latest", "diff", "growth"]].copy()
                scope = h.FLAT_NAMES[ft_code] + " flats"
            ts = ts.sort_values("growth", ascending=False).reset_index(drop=True)
            ts["rank"] = list(range(1, len(ts) + 1))

            avail = list(ts["town"])
            avail.sort()
            t1_idx = avail.index("Tampines") if "Tampines" in avail else 0
            none_opt = "None (view one town only)"

            ca, cb, cc = st.columns([1.4, 1.4, 1.0])
            town1 = ca.selectbox("First town", avail, index=t1_idx, key="town1")
            opts2 = [none_opt] + [t for t in avail if t != town1]
            if "town2" not in st.session_state or st.session_state["town2"] not in opts2:
                st.session_state["town2"] = none_opt
            town2_pick = cb.selectbox("Second town (optional)", opts2, key="town2")
            town2 = "" if town2_pick == none_opt else town2_pick
            cmp_idx = cc.checkbox("Index to base year = 100", key="cmp_idx")

            r1 = ts[ts["town"] == town1].iloc[0]
            b_cap = "2026 Quarter 1" if base_year == 2026 else f"{base_year} average"
            l_cap = model.format_quarter(latest_q) if base_year == 2026 else f"Latest 4 quarters to {model.format_quarter(latest_q)}"

            if town2 == "":
                cmp_html = "".join([
                    card(f"{town1} Change", f"{r1['growth']:+.1f}%", f"Rank {int(r1['rank'])} of {len(ts)} towns ({scope})", "blue"),
                    card(f"{town1} Base Value", h.money(r1["base"]), b_cap),
                    card(f"{town1} Latest Value", h.money(r1["latest"]), l_cap, "apricot"),
                    card("Dollar Change", h.signed_money(r1["diff"]), f"{m_label} change{unit}", "dark-apricot" if r1["diff"] >= 0 else "blue"),
                ])
                st.markdown(f'<div class="grid-4">{cmp_html}</div>', unsafe_allow_html=True)
            else:
                r2 = ts[ts["town"] == town2].iloc[0]
                gap = float(r1["growth"] - r2["growth"])
                dgap = float(r1["diff"] - r2["diff"])
                if np.abs(gap) < 0.05:
                    lead, lnote = "Same growth rate", f"Dollar gap: {h.signed_money(dgap)}"
                elif gap > 0:
                    lead, lnote = f"{town1} faster", f"By {np.abs(gap):.1f} percentage points ({h.signed_money(dgap)} difference)"
                else:
                    lead, lnote = f"{town2} faster", f"By {np.abs(gap):.1f} percentage points ({h.signed_money(-dgap)} difference)"
                cmp_html = "".join([
                    card(town1, f"{r1['growth']:+.1f}%", f"Rank {int(r1['rank'])} | {h.money(r1['base'])} to {h.money(r1['latest'])} ({h.signed_money(r1['diff'])})", "blue"),
                    card(town2, f"{r2['growth']:+.1f}%", f"Rank {int(r2['rank'])} | {h.money(r2['base'])} to {h.money(r2['latest'])} ({h.signed_money(r2['diff'])})"),
                    card("Comparison", lead, lnote, "apricot"),
                ])
                st.markdown(f'<div class="grid-3">{cmp_html}</div>', unsafe_allow_html=True)

            chart_ft = "4-RM" if ft_code == "ALL" else ft_code
            if ft_code == "ALL":
                st.markdown("<p class='hint'>Line chart shows 4-Room quarterly medians. Choose a flat type above to switch.</p>", unsafe_allow_html=True)
            show_plot(plots.town_compare_chart(series_df, val_col, chart_ft, town1, town2, base_year, m_label, cmp_idx))

        # Growth or yearly median map
        st.write("")
        gv, gt = {}, {}
        if map_mode == "Percentage change (base year to 2026)":
            med = g.groupby("town")["growth"].agg("median")
            for tn in med.index:
                gv[tn] = float(med[tn])
                gt[tn] = f"{m_label} change: {gv[tn]:+.1f}%\n{period}"
            hl_g = {hi_r["town"]: [184, 98, 46, 255], town1: [54, 127, 201, 255]}
            is_money, cb_title = False, f"{m_label} Change<br/>{base_year} to 2026"
            m_head = f"Interactive {m_label} Change Map ({period})"
        else:
            yr_df = tables["resale_yearly"] if market == "resale" else tables["rent_yearly"]
            yr_col = "median_price" if market == "resale" else "avg_median_rent"
            yr_lbl = "median resale price" if market == "resale" else "average median rent"
            sub = yr_df[yr_df["year"] == snap_year]
            if ft_code != "ALL":
                sub = sub[sub["flat_type"] == ft_code]
            med = sub.groupby("town")[yr_col].agg("median")
            for tn in med.index:
                gv[tn] = float(med[tn])
                gt[tn] = f"{h.money(gv[tn])}{unit}\n{snap_year} {yr_lbl}"
            hl_g = {town1: [54, 127, 201, 255]}
            is_money, cb_title = True, f"Median {m_label}<br/>{snap_year}"
            m_head = f"Interactive Median {m_label} Map ({snap_year})"
        if town2 != "":
            hl_g[town2] = [32, 32, 32, 255]

        g_deck, gmin, gmax = h.make_map(outline, towns, gv, gt, hl_g)
        st.markdown("### " + m_head)
        st.markdown("<p class='hint'>Hover over any town for exact values. Blue outline marks your first town; off black marks your second town.</p>", unsafe_allow_html=True)
        gm, gl = st.columns([5.0, 1.25])
        gm.pydeck_chart(g_deck, width="stretch")
        gl.markdown(h.colorbar_html(cb_title, gmin, gmax, is_money=is_money), unsafe_allow_html=True)

        # Fastest bar chart and overall Singapore trend
        st.write("")
        bc, tc = st.columns([1.0, 1.25])
        with bc:
            with st.container(border=True):
                show_plot(plots.fastest_bar_chart(g, base_year, latest_q, m_label))
        with tc:
            with st.container(border=True):
                all_towns = list(series_df["town"].unique())
                all_towns.sort()
                t1, t2, t3 = st.columns([2.1, 1.1, 1.0])
                picked = t1.multiselect("Overlay towns (up to 4)", all_towns, key="overlay")[:4]
                use_idx = t2.checkbox("Index to base year = 100", key="t_idx")
                early = 2017 if market == "resale" else 2015
                start_yr = early if t3.checkbox(f"Show from {early}", key="t_hist") else 2020
                fts = model.GROWTH_TYPES if ft_code == "ALL" else [ft_code]
                show_plot(plots.trend_chart(series_df, fts, base_year, start_yr, picked, use_idx, val_col, m_label))

        # Factors linked with faster growth
        st.write("")
        st.markdown(f"### What Goes With Faster {m_label} Growth?")
        st.markdown("<p class='hint'>The <b>Pearson correlation coefficient</b> runs from <b>-1.00</b> (strong opposite relationship) to <b>0.00</b> (no relationship) to <b>+1.00</b> (strong same-direction relationship). Correlation does not prove cause.</p>", unsafe_allow_html=True)
        d1, d2 = st.columns(2)
        drv_names = [h.driver_text(k, market) for k in model.DRIVER_KEYS]
        drv_map = {}
        for k in model.DRIVER_KEYS:
            drv_map[h.driver_text(k, market)] = k
        with d1:
            with st.container(border=True):
                choice = st.selectbox("Compare growth with", drv_names, key="drv")
                show_plot(plots.driver_scatter_chart(drv_df, drv_map[choice], base_year, ft_code, market, m_label))
        with d2:
            with st.container(border=True):
                show_plot(plots.driver_corr_chart(drv_df, market, m_label))
                st.markdown("<p class='hint'>Calculated within each flat type so flat sizes do not skew the result.</p>", unsafe_allow_html=True)


# Tab 3: Data and Method
with tab_data:
    st.markdown("### Official Data Sources (2020 to 2026)")
    src = pd.DataFrame([
        ["Median Rent by Town and Flat Type", "Housing and Development Board", "2005 Quarter 2 to 2026 Quarter 3", "Rental growth rankings, yearly map, and trends"],
        ["Renting Out of Flats (from January 2021)", "Housing and Development Board", f"January 2021 to November 2026 ({total_rent:,} approvals)", "Current 2026 town medians, spread, and counts"],
        ["Resale Flat Prices (from January 2017)", "Housing and Development Board", f"2020 to 2026 ({total_resale:,} transactions)", "Resale growth comparison and median flat age"],
        ["Housing and Development Board Property Information", "Housing and Development Board", f"13,392 blocks ({total_homes:,} residential homes)", "Town housing stock, commercial, and hawker blocks"],
        ["Median Gross Monthly Income by Age and Sex", "Ministry of Manpower", "2020 to 2025 (10 age bands, 15 to 60 and over)", "All-ages income slider defaults"],
        ["OneMap Routing (Public Transport and Driving)", "Singapore Land Authority", f"{len(tables['commute_pt'])} public transport and {len(tables['commute_car'])} driving routes", "Travel times, transfers, and adult card fares"],
        ["Master Plan 2019 Planning Areas, Train Exits, and Bus Stops", "Urban Redevelopment Authority and Land Transport Authority", "55 planning areas, train exits, and bus stops", "Map boundaries and transit access counts"],
    ], columns=["Dataset", "Agency", "Coverage", "Used For"])
    show_table(src, key="sources", wrap=True)

    st.write("")
    mc1, mc2 = st.columns(2)
    with mc1:
        with st.container(border=True):
            st.markdown("### Method")
            st.markdown(
                "- **True monthly cost:** rent plus fares plus travel time (plus car ownership when driving).\n"
                "- **Travel time cost:** minutes divided by 60, times monthly trips, times hourly pay, times chosen percentage (173 working hours per month).\n"
                "- **Single room rent:** 4-Room median rent divided by 3 (adjustable).\n"
                "- **Growth (2020 to 2025):** latest 4-quarter average compared with base-year average (minimum 3 quarters each).\n"
                "- **Growth (2026):** latest 2026 quarter compared with 2026 Quarter 1.\n"
                "- **Drivers:** within-flat-type Pearson correlation coefficient (from -1.00 to +1.00)."
            )
    with mc2:
        with st.container(border=True):
            st.markdown("### Cleaning and Limits")
            st.markdown(
                "- Trimmed extra spaces on text columns (fixes Queenstown from 2016 Quarter 4).\n"
                "- Dropped suppressed cells with fewer than 20 rentals and kept the last copy of 4 duplicated quarters.\n"
                "- Matched Central and Central Area names and all 27 town codes from the property file.\n"
                "- Rental transactions start in January 2021; 2020 rents come from quarterly medians.\n"
                "- Resale quarterly medians require at least 3 sales per quarter.\n"
                "- Tengah is excluded from best-value rankings due to too few 2026 rentals."
            )

    st.write("")
    st.markdown("### Browse Cleaned Data Tables")
    names = [pair[0] for pair in h.TABLE_LIST]
    file_map = {}
    for label, fname in h.TABLE_LIST:
        file_map[label] = fname
    chosen = st.selectbox("Choose a table", names)
    path = h.TABLES + file_map[chosen]
    if os.path.exists(path):
        tbl = pd.read_csv(path)
        st.markdown(f"<p class='hint'>{chosen} — {len(tbl):,} rows. Scroll sideways to read all columns.</p>", unsafe_allow_html=True)
        show_table(h.expand_table(tbl), key="browse", page_size=100)

st.markdown("<div class='footer-box'>Team Parallax  |  D6-Datathon  |  BuildingBloCS December Conference 2026  |  Public data from data.gov.sg and OneMap (Singapore Open Data Licence)  |  All amounts in Singapore dollars</div>", unsafe_allow_html=True)
