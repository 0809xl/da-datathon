"""D6-Datathon | Rent Compass Singapore (Team Parallax)

Interactive Streamlit application covering Housing and Development Board
rental and resale markets from 2020 to 2026.

Run from the python/ folder:
    streamlit run app.py
"""
import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

import model
from common import (
    CLEAN_TABLE_NAMES, DRIVER_LABELS, FLAT_NAMES, HOME_NAMES, TABLES,
    build_interactive_map, colorbar_html, load_tables, money, set_chart_style,
)
from q1_rent_growth import (
    make_driver_corr_chart, make_driver_scatter, make_fastest_bar_chart,
    make_town_compare_chart, make_trend_chart,
)
from q2_best_value import make_breakdown_chart, make_workplace_chart

# Browser tab: Parallax logo and "D6-Datathon", no sidebar
st.set_page_config(
    page_title="D6-Datathon",
    page_icon="assets/parallax_favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)
set_chart_style()

# Visual styling: warm uncoated-paper canvas, muted editorial navy and olive
# accents (no purple, no glow gradients, no drop-shadow clutter),
# Newsreader editorial serif for headings and big figures,
# IBM Plex Sans for body text and tables, restrained squircle corners.
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=Newsreader:ital,opsz,wght@0,6..72,500;0,6..72,600;0,6..72,700;1,6..72,400&display=swap');

html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: #1F201D !important;
    background: #F5F2EB !important;
}
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stMainBlockContainer"] { max-width: 1260px !important; padding-top: 1.5rem !important; padding-bottom: 3rem !important; }

/* Hide sidebar and toggle button completely */
[data-testid="stSidebar"], [data-testid="collapsedControl"], [data-testid="stSidebarCollapsedControl"] {
    display: none !important;
}

/* Crisp centered logo rendering */
[data-testid="stImage"], [data-testid="stImageContainer"] {
    display: flex !important; justify-content: center !important; align-items: center !important; width: 100% !important;
}
[data-testid="stImage"] img { image-rendering: -webkit-optimize-contrast; margin: 0 auto !important; }

/* Body font: IBM Plex Sans for normal and smaller text */
body, p, li, label, input, textarea, button, td, th,
[data-testid="stMetricLabel"], [data-testid="stMetricDelta"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] b,
[data-baseweb="select"], [data-baseweb="radio"] {
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-variant-numeric: tabular-nums;
}

/* Editorial serif strictly for larger words, headings, and big figures */
h1, h2, h3,
h1 span, h2 span, h3 span,
[data-testid="stHeadingWithActionElements"] h1,
[data-testid="stHeadingWithActionElements"] h2,
[data-testid="stHeadingWithActionElements"] h3,
[data-testid="stHeadingWithActionElements"] h1 *,
[data-testid="stHeadingWithActionElements"] h2 *,
[data-testid="stHeadingWithActionElements"] h3 *,
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] * {
    font-family: 'Newsreader', Georgia, serif !important;
    color: #1F201D !important;
    letter-spacing: -0.015em !important;
}
h1 { font-size: 2.3rem !important; font-weight: 600 !important; }
h2 { font-size: 1.65rem !important; font-weight: 600 !important; margin-bottom: 0.25rem !important; }
h3 { font-size: 1.32rem !important; font-weight: 600 !important; margin-bottom: 0.2rem !important; }
h4, h5, h6 { font-family: 'IBM Plex Sans', sans-serif !important; font-weight: 600 !important; }
[data-testid="stMetricValue"] { font-size: 1.55rem !important; font-weight: 600 !important; line-height: 1.15 !important; }
[data-testid="stMetricDelta"] svg { display: none !important; }

/* Centered Editorial Hero */
[data-testid="stMarkdown"]:has(.hero),
[data-testid="stMarkdownContainer"]:has(.hero) {
    width: 100% !important;
    max-width: 100% !important;
    text-align: center !important;
}
.hero {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    text-align: center !important;
    width: 100% !important;
    max-width: 860px !important;
    margin: 10px auto 24px auto !important;
    padding: 0 12px !important;
}
.hero [data-testid="stHeaderActionElements"] { display: none !important; }
.hero-tag {
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: #4B6032;
    font-weight: 600;
    font-size: 0.74rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin: 0 auto 10px auto !important;
    text-align: center !important;
}
.hero .hero-title,
[data-testid="stMarkdownContainer"] .hero-title {
    font-family: 'Newsreader', Georgia, serif !important;
    font-size: clamp(2.15rem, 3.8vw, 3.05rem) !important;
    font-weight: 600 !important;
    line-height: 1.12 !important;
    color: #1F354D !important;
    text-align: center !important;
    margin: 0 auto 12px auto !important;
    padding: 0 !important;
    width: 100% !important;
    max-width: 780px !important;
}
.hero p.hero-sub,
[data-testid="stMarkdownContainer"] p.hero-sub {
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: #5C5850 !important;
    font-size: 0.96rem !important;
    line-height: 1.6 !important;
    text-align: center !important;
    margin: 0 auto 20px auto !important;
    padding: 0 !important;
    width: 100% !important;
    max-width: 660px !important;
}
.stat-strip {
    display: inline-flex;
    flex-wrap: wrap;
    justify-content: center;
    background: #FCFBF8;
    border: 1px solid #DDD6C9;
    border-radius: 14px;
    corner-shape: squircle;
    overflow: hidden;
    margin: 0 auto;
}
.stat-item {
    padding: 10px 20px;
    border-right: 1px solid #E6E0D4;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 1px;
}
.stat-item:last-child { border-right: none; }
.stat-item b {
    font-family: 'Newsreader', Georgia, serif !important;
    font-size: 1.28rem;
    font-weight: 600;
    color: #1F354D;
    line-height: 1.15;
}
.stat-item.olive b { color: #4B6032; }
.stat-item span {
    color: #5C5850;
    font-size: 0.74rem;
    font-weight: 500;
    letter-spacing: 0.01em;
}
@media (max-width: 720px) {
    .stat-strip { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); width: 100%; }
    .stat-item { border-right: none; border-bottom: 1px solid #E6E0D4; }
    .stat-item:nth-child(odd) { border-right: 1px solid #E6E0D4; }
    .stat-item:nth-last-child(-n+2) { border-bottom: none; }
}

/* Flat Editorial Squircle Tabs */
[data-testid="stTabs"] [role="tablist"] {
    display: grid !important; grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
    width: 100% !important; gap: 6px !important;
    background: #EAE5DA !important; padding: 5px !important;
    border-radius: 16px !important; corner-shape: squircle !important;
    border: 1px solid #D9D2C4 !important;
    margin-bottom: 20px !important;
}
[data-testid="stTabs"] button[role="tab"] {
    width: 100% !important; margin: 0 !important;
    border-radius: 12px !important; corner-shape: squircle !important;
    padding: 10px 14px !important; font-family: 'IBM Plex Sans', sans-serif !important;
    font-weight: 500 !important; font-size: 0.9rem !important;
    color: #524E47 !important; background: transparent !important; border: 1px solid transparent !important;
    transition: background 0.15s ease, color 0.15s ease !important;
}
[data-testid="stTabs"] button[role="tab"]:hover { background: #F4F0E8 !important; color: #1F201D !important; }
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {
    background: #FCFBF8 !important; color: #1F354D !important; font-weight: 600 !important;
    border: 1px solid #D5CEC0 !important;
}
[data-testid="stTabs"] button[role="tab"][aria-selected="true"] p { color: #1F354D !important; font-weight: 600 !important; }
[data-testid="stTabHighlight"] { display: none !important; }

/* Summary Grid and Flat Editorial Cards (top rule, no pastel pill badges) */
.kpi-grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin: 14px 0 12px 0; }
.kpi-grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 14px 0 12px 0; }
@media (max-width: 900px) { .kpi-grid-4, .kpi-grid-3 { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.kpi-card {
    background: #FCFBF8; border: 1px solid #DDD6C9; border-top: 3px solid #1F354D;
    border-radius: 16px; corner-shape: squircle; padding: 15px 18px;
    display: flex; flex-direction: column; justify-content: space-between; gap: 5px;
}
.kpi-card.olive { border-top-color: #4B6032; }
.kpi-card.terra { border-top-color: #A64B33; }
.kpi-card.amber { border-top-color: #B27B2B; }
.kpi-top { font-size: 0.72rem; font-weight: 600; color: #5C5850; text-transform: uppercase; letter-spacing: 0.06em; }
.kpi-val {
    font-family: 'Newsreader', Georgia, serif !important;
    font-size: clamp(1.48rem, 2.15vw, 2.0rem); font-weight: 600; color: #1F201D; line-height: 1.12;
}
.kpi-note {
    font-size: 0.78rem; font-weight: 400; color: #5C5850; line-height: 1.35;
}
.kpi-card.olive .kpi-note { color: #3B4C27; }
.kpi-card.terra .kpi-note { color: #7F3926; }
.kpi-card.amber .kpi-note { color: #7B541B; }

/* Understated Editorial Note Banner */
.insight-bar {
    background: #EFECE4; border: 1px solid #DDD6C9; border-left: 3px solid #4B6032;
    border-radius: 12px; corner-shape: squircle; padding: 11px 16px;
    font-size: 0.88rem; line-height: 1.5; color: #1F201D; margin: 6px 0 18px 0;
}
.insight-bar.navy { border-left-color: #1F354D; }
.insight-tag {
    display: inline-block; color: #3B4C27;
    font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em;
    margin-right: 10px;
}
.insight-bar.navy .insight-tag { color: #1F354D; }

/* Vertical Colour Bar Card beside interactive map */
.colorbar-card {
    background: #FCFBF8; border: 1px solid #DDD6C9; border-radius: 16px; corner-shape: squircle;
    padding: 16px 10px;
    display: flex; flex-direction: column; justify-content: space-between; align-items: center;
}
.colorbar-title {
    font-family: 'IBM Plex Sans', sans-serif !important;
    font-size: 0.78rem; font-weight: 600; color: #1F201D; text-align: center; line-height: 1.28;
}
.colorbar-body { display: flex; align-items: stretch; gap: 8px; height: 300px; width: 100%; justify-content: center; }
.colorbar-grad { width: 14px; border-radius: 10px; corner-shape: squircle; border: 1px solid #D5CEC0; flex-shrink: 0; }
.colorbar-labels {
    display: flex; flex-direction: column; justify-content: space-between;
    font-size: 0.73rem; font-weight: 600; color: #1F201D; white-space: nowrap;
}
.colorbar-labels span small { display: block; font-weight: 400; color: #5C5850; font-size: 0.68rem; }
.colorbar-foot { font-size: 0.66rem; color: #5C5850; text-align: center; line-height: 1.25; }

/* Flat Squircle Streamlit native containers, inputs, map, tables */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FCFBF8 !important; border: 1px solid #DDD6C9 !important;
    border-radius: 16px !important; corner-shape: squircle !important;
    padding: 16px 20px !important;
}
[data-testid="stButton"] button {
    border-radius: 12px !important; corner-shape: squircle !important;
    font-family: 'IBM Plex Sans', sans-serif !important; font-weight: 500 !important;
    font-size: 0.84rem !important; border: 1px solid #CFC8BA !important;
    background: #F5F2EB !important; color: #1F354D !important;
    transition: background 0.15s ease, color 0.15s ease !important;
}
[data-testid="stButton"] button:hover {
    background: #1F354D !important; color: #FCFBF8 !important; border-color: #1F354D !important;
}
[data-baseweb="select"] > div {
    border-radius: 10px !important; corner-shape: squircle !important;
    border-color: #D2CABC !important; background: #F5F2EB !important;
}
[data-testid="stDeckGlJsonChart"] {
    border-radius: 16px !important; corner-shape: squircle !important;
    overflow: hidden !important; border: 1px solid #DDD6C9 !important;
}
[data-testid="stDataFrame"] {
    border-radius: 14px !important; corner-shape: squircle !important;
    overflow: hidden !important; border: 1px solid #DDD6C9 !important;
}
[data-testid="stMetric"] {
    background: #F5F2EB !important; border: 1px solid #E0D9CC !important;
    border-radius: 12px !important; corner-shape: squircle !important;
    padding: 10px 14px !important;
}
.hint { color: #5C5850; font-size: 0.84rem; margin: -4px 0 10px 0; line-height: 1.45; }
.footer-box {
    margin-top: 28px; padding-top: 14px; border-top: 1px solid #D9D2C4;
    text-align: center; color: #5C5850; font-size: 0.78rem;
}
footer { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)


def summary_card(label, value, note, tone="navy"):
    return (
        f'<div class="kpi-card {tone}">'
        f'<div class="kpi-top">{label}</div>'
        f'<div class="kpi-val">{value}</div>'
        f'<div class="kpi-note">{note}</div>'
        f"</div>"
    )


def insight_banner(tag, text, tone="olive"):
    st.markdown(
        f'<div class="insight-bar {tone}"><span class="insight-tag">{tag}</span>{text}</div>',
        unsafe_allow_html=True,
    )


def signed_money(value):
    if value >= 0:
        return f"+S${abs(value):,.0f}"
    return f"-S${abs(value):,.0f}"


def show_chart(fig):
    st.pyplot(fig, width="stretch")
    plt.close(fig)


def get_status(row):
    if row["missing"] == "rent":
        return "Too few rentals"
    if row["missing"] == "route":
        return "No route"
    if row["ok_budget"] == False:
        return "Over limit by " + money(row["over"])
    if row["ok_time"] == False:
        return "Too far"
    return "Fits"


def get_driver_label(col_name, market_code):
    if col_name == "base":
        if market_code == "resale":
            return "Starting resale price in base year (Singapore dollars)"
        return "Starting monthly rent in base year (Singapore dollars)"
    return DRIVER_LABELS[col_name]


COLUMN_DISPLAY_NAMES = {
    "quarter": "Quarter",
    "year": "Year",
    "town": "Town",
    "flat_type": "Flat type",
    "median_rent": "Median monthly rent (Singapore dollars)",
    "avg_median_rent": "Average median monthly rent (Singapore dollars)",
    "quarters_reported": "Quarters reported",
    "p25": "25th percentile rent (Singapore dollars)",
    "p75": "75th percentile rent (Singapore dollars)",
    "rentals": "Number of rentals",
    "approvals": "Rental approvals",
    "median_price": "Median resale price (Singapore dollars)",
    "median_sqm": "Median floor area (square metres)",
    "median_lease": "Median lease start year",
    "sales": "Number of resale transactions",
    "flat_age": "Median flat age (years)",
    "age_group": "Age band (years)",
    "male": "Male median income (Singapore dollars)",
    "female": "Female median income (Singapore dollars)",
    "average": "Average median income (Singapore dollars)",
    "workplace": "Workplace",
    "label": "Workplace name",
    "park_per_day": "Daily parking estimate (Singapore dollars)",
    "median_min": "Median travel time (minutes)",
    "fastest_min": "Fastest travel time (minutes)",
    "slowest_min": "Slowest travel time (minutes)",
    "fare": "Adult card fare (Singapore dollars)",
    "transfers": "Transfers",
    "walk_min": "Walking time (minutes)",
    "drive_min": "Driving time (minutes)",
    "drive_km": "Driving distance (kilometres)",
    "mature": "Estate maturity",
    "lat": "Latitude",
    "lon": "Longitude",
    "km_to_cbd": "Distance to Central Business District (kilometres)",
    "mrt_lrt_stations": "Mass Rapid Transit and Light Rail Transit stations",
    "bus_stops_per_km2": "Bus stops per square kilometre",
    "total_dwelling_units": "Total residential dwelling units",
    "commercial_blocks": "Commercial blocks",
    "hawker_blocks": "Market and hawker blocks",
}

FLAT_CELL_NAMES = {
    "2-RM": "2-Room",
    "3-RM": "3-Room",
    "4-RM": "4-Room",
    "5-RM": "5-Room",
    "EXEC": "Executive",
    "1-ROOM": "1-Room",
    "2-ROOM": "2-Room",
    "3-ROOM": "3-Room",
    "4-ROOM": "4-Room",
    "5-ROOM": "5-Room",
    "EXECUTIVE": "Executive",
}


def format_table_for_display(df):
    """Expand column headings and coded values so no short forms appear in the table viewer."""
    out = df.copy()
    if "flat_type" in out.columns:
        out["flat_type"] = out["flat_type"].apply(
            lambda v: FLAT_CELL_NAMES[str(v)] if str(v) in FLAT_CELL_NAMES else str(v)
        )
    if "quarter" in out.columns:
        out["quarter"] = out["quarter"].apply(lambda v: model.format_quarter(str(v)))
    if "mature" in out.columns:
        out["mature"] = out["mature"].apply(lambda v: "Mature" if int(v) == 1 else "Non-mature")
    if "label" in out.columns:
        out["label"] = out["label"].apply(lambda v: str(v).replace("(CBD)", "(Central Business District)"))
    new_cols = {}
    for c in out.columns:
        new_cols[c] = COLUMN_DISPLAY_NAMES[c] if c in COLUMN_DISPLAY_NAMES else c.replace("_", " ").capitalize()
    return out.rename(columns=new_cols)


# Load cleaned tables
tables = load_tables()
workplaces_df = tables["workplaces"]
towns_df = tables["towns"]
rent_yearly_df = tables["rent_yearly"]
resale_yearly_df = tables["resale_2020"]
outline_df = tables["outline"]

# Lookup dictionaries
hub_labels, label_to_hub, hub_to_label = [], {}, {}
for i, row in workplaces_df.iterrows():
    lbl = row["label"]
    hid = row["workplace"]
    hub_labels.append(lbl)
    label_to_hub[lbl] = hid
    hub_to_label[hid] = lbl

home_labels, label_to_home = [], {}
for code, lbl in HOME_NAMES.items():
    home_labels.append(lbl)
    label_to_home[lbl] = code

ft_labels = ["All flat types"]
label_to_ft = {"All flat types": "ALL"}
for code, lbl in FLAT_NAMES.items():
    ft_labels.append(lbl)
    label_to_ft[lbl] = code


# Callbacks for the all-ages slider and household size switch
def sync_income_from_age():
    _, base_pay = model.get_income_for_age(tables, st.session_state["user_age"])
    multiplier = 2 if st.session_state["household_mode"] == "Couple (2 earners)" else 1
    st.session_state["income"] = min(16000, base_pay * multiplier)


def sync_household_change():
    sync_income_from_age()
    if st.session_state["household_mode"] == "Couple (2 earners)":
        st.session_state["home_label"] = HOME_NAMES["3-ROOM"]
        if st.session_state["hub2_label"] == "None":
            cbd_lbl = hub_to_label["Raffles Place"]
            st.session_state["hub2_label"] = cbd_lbl if st.session_state["hub_label"] == "Tampines" else "Tampines"
    else:
        st.session_state["home_label"] = HOME_NAMES["ROOM"]
        st.session_state["hub2_label"] = "None"


# Default session state
_, default_pay = model.get_income_for_age(tables, 27)
defaults = {
    "user_age": 27,
    "household_mode": "Solo (1 earner)",
    "hub_label": hub_to_label["Raffles Place"],
    "hub2_label": "None",
    "income": default_pay,
    "share": 30,
    "home_label": HOME_NAMES["ROOM"],
    "mode_label": "Public transport",
    "days": 5,
    "time_value": 50,
    "max_min": 90,
    "car_km": 0.30,
    "car_fixed": 1500,
    "room_div": 3.0,
    "min_n": 20,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v


# ---------------------------------------------------------------- Hero (no sidebar)
_, logo_col, _ = st.columns([3.1, 1.3, 3.1])
with logo_col:
    st.image("assets/parallax_logo.png", width=185)

total_approvals = int(tables["rent_approvals_yearly"]["approvals"].sum())
total_resale = int(tables["resale_2020"]["sales"].sum())
total_units = int(towns_df["total_dwelling_units"].sum())
st.markdown(
    f"""
<div class="hero">
    <div class="hero-tag">D6-Datathon &nbsp;&middot;&nbsp; Singapore Housing and Development Board Analysis &nbsp;&middot;&nbsp; 2020 to 2026</div>
    <h1 class="hero-title">Where Housing Costs Rose Fastest and Where Value Wins</h1>
    <p class="hero-sub">Compare real Housing and Development Board rents, resale prices, and OneMap commutes across 27 towns to find the lowest true monthly cost. All amounts are in Singapore dollars.</p>
    <div class="stat-strip">
        <div class="stat-item"><b>2020 to 2026</b><span>Quarterly Medians</span></div>
        <div class="stat-item olive"><b>{total_approvals:,}</b><span>Rental Approvals</span></div>
        <div class="stat-item"><b>{total_resale:,}</b><span>Resale Transactions</span></div>
        <div class="stat-item olive"><b>{total_units:,}</b><span>Residential Homes</span></div>
    </div>
</div>
""",
    unsafe_allow_html=True,
)

tab_value, tab_growth, tab_data = st.tabs([
    "Best Value and Map",
    "Rental and Resale Growth",
    "Data and Method",
])


# ================================================================ TAB 1: BEST VALUE AND MAP
with tab_value:
    with st.container(border=True):
        a_col, h_col = st.columns([2.2, 1.3])
        a_col.slider(
            "Your age (years) — slides across all official income age bands",
            min_value=15, max_value=75, step=1,
            key="user_age", on_change=sync_income_from_age,
        )
        age_band, band_pay = model.get_income_for_age(tables, st.session_state["user_age"])
        if st.session_state["household_mode"] == "Couple (2 earners)":
            pay_note = f"{money(band_pay)} per earner ({money(band_pay * 2)} combined for 2 earners)"
        else:
            pay_note = f"{money(band_pay)} per month"
        a_col.markdown(
            f"<p class='hint' style='margin-top:-8px;'>Ministry of Manpower 2025 median income "
            f"(age band {age_band}, excluding employer Central Provident Fund): <b>{pay_note}</b>. "
            f"You can fine-tune your exact income below.</p>",
            unsafe_allow_html=True,
        )
        h_col.radio(
            "Household size",
            ["Solo (1 earner)", "Couple (2 earners)"],
            key="household_mode", horizontal=True, on_change=sync_household_change,
        )

        q1, q2, q3, q4 = st.columns([1.35, 1.35, 1.15, 1.05])
        q1.selectbox("Workplace", hub_labels, key="hub_label")
        q2.selectbox("Partner workplace", ["None"] + hub_labels, key="hub2_label")
        q3.selectbox("Home type", home_labels, key="home_label")
        q4.radio("Transport mode", ["Public transport", "Private car"], key="mode_label", horizontal=True)

    # Read active inputs and rank all 27 towns
    hub = label_to_hub[st.session_state["hub_label"]]
    hub2 = "" if st.session_state["hub2_label"] == "None" else label_to_hub[st.session_state["hub2_label"]]
    home = label_to_home[st.session_state["home_label"]]
    mode = "car" if st.session_state["mode_label"] == "Private car" else "pt"

    result = model.rank_towns(
        tables, hub, hub2,
        st.session_state["income"], st.session_state["share"], home, mode,
        st.session_state["days"], st.session_state["time_value"], st.session_state["max_min"],
        st.session_state["car_km"], st.session_state["car_fixed"],
        st.session_state["room_div"], st.session_state["min_n"],
    )

    best = result["best"]
    cheap = result["cheap"]
    where_text = hub_to_label[hub] if hub2 == "" else hub_to_label[hub] + " and " + hub_to_label[hub2]

    if best is None:
        insight_banner(
            "No match",
            "Raise your rent budget, lengthen your maximum commute, or pick a smaller home in the editor below.",
            "navy",
        )
    else:
        cost_parts = "Rent, fuel, parking, time, and car ownership" if mode == "car" else "Rent, fares, and travel time"
        cards_html = "".join([
            summary_card("Best-Value Town", best["town"], f"Rank 1 of {len(result['eligible'])} fitting towns", "olive"),
            summary_card("True Monthly Cost", money(best["total"]), cost_parts, "navy"),
            summary_card("Monthly Rent", money(best["rent"]), f"{best['basis']} (limit {money(result['budget'])})", "amber"),
            summary_card(
                "One-Way Commute",
                f"{round(best['max_min_trip'])} minutes",
                f"Time value: {money(best['time'])} per month",
                "terra" if best["max_min_trip"] > 50 else "olive",
            ),
        ])
        st.markdown(f'<div class="kpi-grid-4">{cards_html}</div>', unsafe_allow_html=True)

        if cheap is not None and cheap["town"] != best["town"]:
            be_txt = (
                f" ({cheap['town']} wins only if you value your time below <b>S${result['break_even']:.2f} per hour</b>)"
                if result["break_even"] is not None else ""
            )
            insight_banner(
                "Key insight",
                f"<b>{best['town']}</b> beats the cheapest-rent town <b>{cheap['town']}</b> ({money(cheap['rent'])}) "
                f"by <b>{money(result['saving'])} per month</b> once fares and commute time are counted{be_txt}.",
            )
        else:
            insight_banner(
                "Key insight",
                f"For <b>{where_text}</b>, <b>{best['town']}</b> has both the lowest rent and the best overall value.",
            )

        # Interactive colour-coded town polygon map and vertical colour bar
        val_dict, tip_dict = {}, {}
        for i, row in result["table"].iterrows():
            tn = row["town"]
            if row["missing"] == "" and row["ok_budget"] and row["ok_time"]:
                val_dict[tn] = float(row["total"])
                tip_dict[tn] = (
                    f"Rank {int(row['rank'])} | True cost: <b>{money(row['total'])} per month</b><br/>"
                    f"Rent: {money(row['rent'])} | Fares: {money(row['fare'])} | Travel time: {money(row['time'])}<br/>"
                    f"Commute: {round(row['max_min_trip'])} minutes one way"
                )
            else:
                tip_dict[tn] = get_status(row)

        hl = {best["town"]: [31, 53, 77, 255]}
        if cheap is not None and cheap["town"] != best["town"]:
            hl[cheap["town"]] = [166, 75, 51, 255]

        hub_row = model.get_workplace_row(tables, hub)
        deck, vmin, vmax = build_interactive_map(
            outline_df, towns_df, val_dict, tip_dict, mode="cost",
            highlight_dict=hl, work_point=(hub_row["lon"], hub_row["lat"], hub_row["label"]), height=450,
        )

        st.markdown("### Interactive True-Cost Map by Town")
        st.markdown(
            "<p class='hint'>Hover over any town for exact monthly figures. Zoom or drag freely. "
            "Navy outline marks the best-value town.</p>",
            unsafe_allow_html=True,
        )
        m_col, leg_col = st.columns([5.0, 1.25])
        with m_col:
            st.pydeck_chart(deck, width="stretch")
        with leg_col:
            st.markdown(colorbar_html("True Cost<br/>per Month", vmin, vmax, mode="cost", is_money=True, height=450), unsafe_allow_html=True)

        # Two-column visual insights: Breakdown and Workplace comparison
        st.write("")
        ch1, ch2 = st.columns(2)
        with ch1:
            with st.container(border=True):
                show_chart(make_breakdown_chart(result, where_text, width=6.2))
        with ch2:
            with st.container(border=True):
                wp_rows = []
                for i, wr in workplaces_df.iterrows():
                    wname = wr["workplace"]
                    r_w = model.rank_towns(
                        tables, wname, "", st.session_state["income"], st.session_state["share"], home, mode,
                        st.session_state["days"], st.session_state["time_value"], st.session_state["max_min"],
                        st.session_state["car_km"], st.session_state["car_fixed"],
                        st.session_state["room_div"], st.session_state["min_n"],
                    )
                    if r_w["best"] is not None and r_w["cheap"] is not None:
                        wp_rows.append({
                            "workplace": wname,
                            "best_town": r_w["best"]["town"],
                            "best_cost": int(np.round(r_w["best"]["total"])),
                            "cheap_town": r_w["cheap"]["town"],
                            "cheap_cost": int(np.round(r_w["cheap"]["total"])),
                            "saving": int(np.round(r_w["saving"])),
                        })
                if len(wp_rows) > 0:
                    show_chart(make_workplace_chart(pd.DataFrame(wp_rows)))
                else:
                    st.write("Adjust your budget to compare all 7 workplaces.")

    # Budget and commute editor placed right beside "Inspect One Town"
    st.write("")
    edit_col, insp_col = st.columns([1.05, 1.25])
    with edit_col:
        with st.container(border=True):
            st.markdown("### Edit Budget and Commute")
            budget_now = st.session_state["income"] * st.session_state["share"] / 100
            st.markdown(
                f"<p class='hint'>Rent limit: <b>{money(budget_now)} per month</b>  |  "
                f"Time value: <b>S${result['hourly_time_val']:.2f} per hour</b></p>",
                unsafe_allow_html=True,
            )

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

    with insp_col:
        with st.container(border=True):
            st.markdown("### Inspect One Town")
            t_all = result["table"].copy()
            t_all["Status"] = t_all.apply(get_status, axis=1)
            valid_t = t_all[t_all["missing"] == ""].copy()
            if len(valid_t) == 0:
                st.write("No towns have enough rentals for this setting.")
            else:
                valid_names = list(valid_t["town"])
                default_idx = valid_names.index(best["town"]) if (best is not None and best["town"] in valid_names) else 0
                pick = st.selectbox("Select town", valid_names, index=default_idx)
                rp = valid_t[valid_t["town"] == pick].iloc[0]
                tf = towns_df[towns_df["town"] == pick].iloc[0]

                im1, im2 = st.columns(2)
                im1.metric("Typical Monthly Rent", money(rp["rent"]), f"Middle 50 percent: {money(rp['p25'])} to {money(rp['p75'])}")
                im2.metric("True Monthly Cost", money(rp["total"]), rp["Status"])

                legs = result["legs_by_town"][pick]
                im3, im4 = st.columns(2)
                if mode == "pt":
                    leg0 = legs[0]
                    tr_word = "transfer" if float(leg0["transfers"]) == 1 else "transfers"
                    im3.metric(
                        "Public Transport Commute",
                        f"{leg0['min']:.0f} minutes",
                        f"{leg0['fastest']:.0f} to {leg0['slowest']:.0f} minutes, {leg0['transfers']:g} {tr_word}",
                    )
                    im4.metric(
                        "Transit Access",
                        f"{int(tf['mrt_lrt_stations'])} train stations",
                        f"{tf['bus_stops_per_km2']:.1f} bus stops per square kilometre",
                    )
                else:
                    leg0 = legs[0]
                    im3.metric("Driving Commute", f"{leg0['min']:.0f} minutes", f"{leg0['km']:.1f} kilometres")
                    im4.metric("One-Way Trip Cost", f"S${leg0['cost']:.2f}", f"{tf['km_to_cbd']:.1f} kilometres to centre")

                st.markdown(
                    f"<p class='hint' style='margin-top:8px;'>Housing stock: <b>{int(tf['total_dwelling_units']):,} residential homes</b>  |  "
                    f"<b>{int(tf['commercial_blocks']):,} commercial blocks</b>  |  "
                    f"<b>{int(tf['hawker_blocks']):,} market and hawker blocks</b>  |  "
                    f"<b>{tf['km_to_cbd']:.1f} kilometres</b> from Central Business District</p>",
                    unsafe_allow_html=True,
                )

                if best is not None and pick != best["town"]:
                    diff = float(rp["total"] - best["total"])
                    direction = "more" if diff >= 0 else "less"
                    insight_banner(
                        "Comparison",
                        f"<b>{pick}</b> is <b>{money(abs(diff))} per month {direction}</b> than <b>{best['town']}</b> "
                        f"in true cost ({int(rp['rentals'])} rentals in 2026).",
                        "navy",
                    )
                else:
                    insight_banner(
                        "Top pick",
                        f"<b>{pick}</b> is currently rank 1 for your setup ({int(rp['rentals'])} rentals in 2026).",
                        "olive",
                    )

    # Full town ranking table
    st.write("")
    st.markdown("### All Towns Ranked")
    filt = st.radio("Show", ["All towns", "Fits only", "Outside limit or missing"], horizontal=True)
    disp = t_all.copy()
    if filt == "Fits only":
        disp = disp[disp["Status"] == "Fits"]
    elif filt == "Outside limit or missing":
        disp = disp[disp["Status"] != "Fits"]

    disp["Town"] = disp["town"]
    disp["Rank"] = disp["rank"]
    disp["Rent (Singapore dollars)"] = np.round(disp["rent"], 0)
    disp["Fares (Singapore dollars)"] = np.round(disp["fare"], 0)
    disp["Travel time (Singapore dollars)"] = np.round(disp["time"], 0)
    disp["Car ownership (Singapore dollars)"] = np.round(disp["fixed"], 0)
    disp["True monthly cost (Singapore dollars)"] = np.round(disp["total"], 0)
    disp["One-way minutes"] = np.round(disp["max_min_trip"], 0)

    if mode == "car":
        cols = [
            "Rank", "Town", "Rent (Singapore dollars)", "Fares (Singapore dollars)",
            "Travel time (Singapore dollars)", "Car ownership (Singapore dollars)",
            "True monthly cost (Singapore dollars)", "One-way minutes", "Status",
        ]
    else:
        cols = [
            "Rank", "Town", "Rent (Singapore dollars)", "Fares (Singapore dollars)",
            "Travel time (Singapore dollars)", "True monthly cost (Singapore dollars)",
            "One-way minutes", "Status",
        ]
    st.dataframe(disp[cols], hide_index=True, width="stretch")


# ================================================================ TAB 2: RENTAL AND RESALE GROWTH
with tab_growth:
    with st.container(border=True):
        gc1, gc2, gc3 = st.columns([1.2, 1.0, 1.45])
        market_choice = gc1.radio(
            "Housing market",
            ["Rental houses", "Resale houses"],
            index=0, horizontal=True, key="growth_market",
        )
        ft_choice_label = gc2.selectbox("Flat type", ft_labels, index=2, key="growth_flat_type")
        map_mode = gc3.radio(
            "Map colour",
            ["Percentage change (base year to 2026)", "Median value (by year)"],
            horizontal=True, key="growth_map_mode",
        )

        by_col, sy_col = st.columns([1.6, 1.1])
        base_year = by_col.radio(
            "Base year (2020 to 2026)",
            [2020, 2021, 2022, 2023, 2024, 2025, 2026],
            index=0, horizontal=True, key="growth_base_year",
        )
        snap_year = 2026
        if map_mode == "Median value (by year)":
            snap_year = sy_col.slider("Inspect map year", 2020, 2026, 2026, key="growth_snap_year")
        elif base_year == 2026:
            sy_col.markdown(
                "<p class='hint' style='margin-top:26px;'>Base year 2026 compares 2026 Quarter 1 "
                "against the latest reported 2026 quarter.</p>",
                unsafe_allow_html=True,
            )

    market_code = "resale" if market_choice == "Resale houses" else "rent"
    market_label = "Resale" if market_code == "resale" else "Rental"
    unit_suffix = "" if market_code == "resale" else " per month"
    series_df, value_col = model.get_market_series(tables, market_code)
    latest_qs = model.get_latest_quarters(series_df)
    latest_q = latest_qs[-1]
    period_label = model.get_period_label(series_df, base_year)

    ft_code = label_to_ft[ft_choice_label]
    if ft_code == "ALL":
        g = model.get_all_growth(series_df, base_year, value_col)
        if len(g) > 0:
            g["label"] = g["town"] + " - " + g["flat_type"].map(FLAT_NAMES)
    else:
        g = model.get_growth(series_df, ft_code, base_year, value_col)
        if len(g) > 0:
            g["label"] = g["town"]

    if len(g) == 0:
        insight_banner("No data", "Not enough reported quarters for this selection. Choose another base year or flat type.", "navy")
    else:
        # Highest and lowest summary cards
        high_row = g.iloc[0]
        low_row = g.iloc[-1]
        g_cards = "".join([
            summary_card("Highest Growth", f"{high_row['growth']:+.1f}%", high_row["label"], "terra"),
            summary_card("Lowest Growth", f"{low_row['growth']:+.1f}%", low_row["label"], "navy"),
            summary_card("Pairs Compared", str(len(g)), period_label, "olive"),
        ])
        st.markdown(f'<div class="kpi-grid-3">{g_cards}</div>', unsafe_allow_html=True)

        driver_df = model.build_driver_table(tables, base_year, market=market_code)
        best_key, best_corr = None, 0.0
        for dk in model.DRIVER_KEYS:
            cv = model.calc_corr_within(driver_df, dk)
            if cv is not None and abs(cv) > abs(best_corr):
                best_corr = cv
                best_key = dk

        driver_sentence = ""
        if best_key is not None:
            driver_sentence = (
                f" Strongest linked factor: <b>{get_driver_label(best_key, market_code)}</b> "
                f"(Pearson correlation coefficient = <b>{best_corr:+.2f}</b>)."
            )
        insight_banner(
            "Key insight",
            f"Across {len(g)} compared {market_choice.lower()} groups ({period_label}), changes ranged from "
            f"<b>{low_row['growth']:+.1f}%</b> ({low_row['label']}) to <b>{high_row['growth']:+.1f}%</b> ({high_row['label']})."
            f"{driver_sentence}",
            "navy",
        )

        # Two-dropdown town growth selector and comparison (supports 1 town or 2 towns)
        st.write("")
        with st.container(border=True):
            st.markdown("### Compare Desired Towns")
            st.markdown(
                "<p class='hint'>Choose one town to view its growth alone, or pick a second town to compare side by side.</p>",
                unsafe_allow_html=True,
            )

            if ft_code == "ALL":
                town_summary = g.groupby("town")[["base", "latest", "growth"]].agg("median").reset_index()
                town_summary["diff"] = town_summary["latest"] - town_summary["base"]
                scope_note = "Median across flat types"
            else:
                town_summary = g[["town", "base", "latest", "diff", "growth"]].copy()
                scope_note = f"{FLAT_NAMES[ft_code]} flats"
            town_summary = town_summary.sort_values("growth", ascending=False, kind="mergesort").reset_index(drop=True)
            town_summary["rank"] = list(range(1, len(town_summary) + 1))

            avail_growth_towns = sorted(list(town_summary["town"]))
            default_t1 = avail_growth_towns.index("Tampines") if "Tampines" in avail_growth_towns else 0
            no_second_label = "None (view one town only)"

            tc_a, tc_b, tc_c = st.columns([1.4, 1.4, 1.0])
            town1 = tc_a.selectbox("First town", avail_growth_towns, index=default_t1, key="compare_town_1")
            second_options = [no_second_label] + [t for t in avail_growth_towns if t != town1]
            if st.session_state.get("compare_town_2") not in second_options:
                st.session_state["compare_town_2"] = no_second_label
            town2_pick = tc_b.selectbox("Second town (optional)", second_options, key="compare_town_2")
            town2 = "" if town2_pick == no_second_label else town2_pick
            cmp_index = tc_c.checkbox("Index to base year = 100", key="compare_index")

            r1 = town_summary[town_summary["town"] == town1].iloc[0]
            base_caption = "2026 Quarter 1" if base_year == 2026 else f"{base_year} average"
            late_caption = model.format_quarter(latest_q) if base_year == 2026 else f"Latest 4 quarters to {model.format_quarter(latest_q)}"

            if town2 == "":
                cmp_cards = "".join([
                    summary_card(f"{town1} Change", f"{r1['growth']:+.1f}%", f"Rank {int(r1['rank'])} of {len(town_summary)} towns ({scope_note})", "olive"),
                    summary_card(f"{town1} Base Value", money(r1["base"]), base_caption, "navy"),
                    summary_card(f"{town1} Latest Value", money(r1["latest"]), late_caption, "amber"),
                    summary_card("Dollar Change", signed_money(r1["diff"]), f"{market_label} change{unit_suffix}", "terra" if r1["diff"] >= 0 else "olive"),
                ])
                st.markdown(f'<div class="kpi-grid-4">{cmp_cards}</div>', unsafe_allow_html=True)
            else:
                r2 = town_summary[town_summary["town"] == town2].iloc[0]
                gap_pct = float(r1["growth"] - r2["growth"])
                gap_dollars = float(r1["diff"] - r2["diff"])
                if abs(gap_pct) < 0.05:
                    leader_title = "Same growth rate"
                    leader_note = f"Dollar change gap: {signed_money(gap_dollars)}"
                elif gap_pct > 0:
                    leader_title = f"{town1} faster"
                    leader_note = f"By {abs(gap_pct):.1f} percentage points ({signed_money(gap_dollars)} difference)"
                else:
                    leader_title = f"{town2} faster"
                    leader_note = f"By {abs(gap_pct):.1f} percentage points ({signed_money(-gap_dollars)} difference)"

                cmp_cards = "".join([
                    summary_card(
                        town1,
                        f"{r1['growth']:+.1f}%",
                        f"Rank {int(r1['rank'])} | {money(r1['base'])} to {money(r1['latest'])} ({signed_money(r1['diff'])})",
                        "olive",
                    ),
                    summary_card(
                        town2,
                        f"{r2['growth']:+.1f}%",
                        f"Rank {int(r2['rank'])} | {money(r2['base'])} to {money(r2['latest'])} ({signed_money(r2['diff'])})",
                        "navy",
                    ),
                    summary_card("Comparison", leader_title, leader_note, "amber"),
                ])
                st.markdown(f'<div class="kpi-grid-3">{cmp_cards}</div>', unsafe_allow_html=True)

            chart_ft = "4-RM" if ft_code == "ALL" else ft_code
            if ft_code == "ALL":
                st.markdown(
                    "<p class='hint'>Line chart shows 4-Room quarterly medians. "
                    "Select a specific flat type above to plot another flat size.</p>",
                    unsafe_allow_html=True,
                )
            show_chart(
                make_town_compare_chart(
                    series_df, value_col, chart_ft, town1, town2,
                    base_year=base_year, start_year=2020, market_label=market_label, use_index=cmp_index,
                )
            )

        # Interactive growth OR yearly-value map (2020 to 2026)
        st.write("")
        g_vals, g_tips = {}, {}
        if map_mode == "Percentage change (base year to 2026)":
            med_g = g.groupby("town")["growth"].agg("median")
            for tn in med_g.index:
                val = float(med_g[tn])
                g_vals[tn] = val
                g_tips[tn] = f"{market_label} change ({period_label}): <b>{val:+.1f}%</b>"
            hl_g = {high_row["town"]: [166, 75, 51, 255]}
            hl_g[town1] = [75, 96, 50, 255]
            if town2 != "":
                hl_g[town2] = [31, 53, 77, 255]
            g_deck, g_min, g_max = build_interactive_map(outline_df, towns_df, g_vals, g_tips, mode="growth", highlight_dict=hl_g, height=440)
            cb_title = f"{market_label} Change<br/>{base_year} to 2026"
            cb_html = colorbar_html(cb_title, g_min, g_max, mode="growth", is_money=False, height=440)
            map_heading = f"Interactive {market_label} Change Map ({period_label})"
        else:
            if market_code == "resale":
                yr_sub = resale_yearly_df[resale_yearly_df["year"] == snap_year]
                yr_col = "median_price"
                yr_label = "median resale price"
            else:
                yr_sub = rent_yearly_df[rent_yearly_df["year"] == snap_year]
                yr_col = "avg_median_rent"
                yr_label = "average median rent"
            if ft_code != "ALL":
                yr_sub = yr_sub[yr_sub["flat_type"] == ft_code]
            med_y = yr_sub.groupby("town")[yr_col].agg("median")
            for tn in med_y.index:
                val = float(med_y[tn])
                g_vals[tn] = val
                g_tips[tn] = f"{snap_year} {yr_label}: <b>{money(val)}{unit_suffix}</b>"
            hl_g = {town1: [75, 96, 50, 255]}
            if town2 != "":
                hl_g[town2] = [31, 53, 77, 255]
            g_deck, g_min, g_max = build_interactive_map(outline_df, towns_df, g_vals, g_tips, mode="cost", highlight_dict=hl_g, height=440)
            cb_title = f"Median {market_label}<br/>{snap_year}"
            cb_html = colorbar_html(cb_title, g_min, g_max, mode="cost", is_money=True, height=440)
            map_heading = f"Interactive Median {market_label} Map ({snap_year})"

        st.markdown("### " + map_heading)
        st.markdown(
            "<p class='hint'>Hover over any town for exact values. Olive outline marks your first selected town; "
            "navy outline marks your second town (when selected).</p>",
            unsafe_allow_html=True,
        )
        gm_col, gl_col = st.columns([5.0, 1.25])
        with gm_col:
            st.pydeck_chart(g_deck, width="stretch")
        with gl_col:
            st.markdown(cb_html, unsafe_allow_html=True)

        # Bar chart and overall Singapore trend
        st.write("")
        b_col, tr_col = st.columns([1.0, 1.25])
        with b_col:
            with st.container(border=True):
                show_chart(make_fastest_bar_chart(g, base_year, latest_q, 12, market_label))
        with tr_col:
            with st.container(border=True):
                avail_towns = sorted(list(series_df["town"].unique()))
                tc1, tc2, tc3 = st.columns([2.1, 1.1, 1.0])
                picked_towns = tc1.multiselect("Overlay towns (up to 4)", avail_towns, key="trend_overlay_towns")
                if len(picked_towns) > 4:
                    picked_towns = picked_towns[0:4]
                use_index = tc2.checkbox("Index to base year = 100", key="trend_index")
                earliest_hist = 2017 if market_code == "resale" else 2015
                show_hist = tc3.checkbox(f"Show from {earliest_hist}", key="trend_hist")
                start_yr = earliest_hist if show_hist else 2020
                show_fts = model.GROWTH_TYPES if ft_code == "ALL" else [ft_code]
                show_chart(
                    make_trend_chart(
                        series_df, show_fts, base_year, start_yr, picked_towns,
                        use_index=use_index, value_col=value_col, market_label=market_label,
                    )
                )

        # Drivers
        st.write("")
        st.markdown(f"### What Goes With Faster {market_label} Growth?")
        st.markdown(
            "<p class='hint'>The <b>Pearson correlation coefficient</b> measures how closely two numbers move together, "
            "from <b>-1.00</b> (strong opposite relationship) to <b>0.00</b> (no relationship) to <b>+1.00</b> "
            "(strong same-direction relationship). Correlation does not prove cause.</p>",
            unsafe_allow_html=True,
        )
        d1, d2 = st.columns(2)
        drv_labels = [get_driver_label(k, market_code) for k in model.DRIVER_KEYS]
        label_to_drv = {get_driver_label(k, market_code): k for k in model.DRIVER_KEYS}
        with d1:
            with st.container(border=True):
                drv_label = st.selectbox("Compare growth with", drv_labels, key="driver_select")
                show_chart(make_driver_scatter(driver_df, label_to_drv[drv_label], base_year, ft_code, market_label))
        with d2:
            with st.container(border=True):
                show_chart(make_driver_corr_chart(driver_df, market_label))
                st.markdown(
                    "<p class='hint' style='margin-top:4px;'>Calculated within each flat type so flat-size differences "
                    "do not distort the relationship.</p>",
                    unsafe_allow_html=True,
                )


# ================================================================ TAB 3: DATA AND METHOD
with tab_data:
    st.markdown("### Official Data Sources (2020 to 2026)")
    src_df = pd.DataFrame([
        [
            "Median Rent by Town and Flat Type",
            "Housing and Development Board",
            "2005 Quarter 2 to 2026 Quarter 3 (2020 to 2026 focus)",
            "Rental growth rankings, yearly map, and trend charts",
        ],
        [
            "Renting Out of Flats (from January 2021)",
            "Housing and Development Board",
            f"January 2021 to November 2026 ({total_approvals:,} approvals)",
            "Current 2026 town medians, spread, and counts",
        ],
        [
            "Resale Flat Prices (from January 2017)",
            "Housing and Development Board",
            f"2020 to 2026 ({total_resale:,} transactions; quarterly to 2026 Quarter 4)",
            "Resale growth comparison, yearly map, and median flat age",
        ],
        [
            "Housing and Development Board Property Information",
            "Housing and Development Board",
            f"13,392 blocks (10,817 residential; {total_units:,} dwelling units)",
            "Town housing stock, commercial blocks, and market or hawker blocks",
        ],
        [
            "Median Gross Monthly Income by Age and Sex",
            "Ministry of Manpower",
            "2020 to 2025 (all 10 age bands, 15 to 19 through 60 and over)",
            "All-ages income slider defaults (excluding employer Central Provident Fund)",
        ],
        [
            "OneMap Routing (Public Transport and Driving)",
            "Singapore Land Authority",
            f"{len(tables['commute_pt'])} public transport and {len(tables['commute_car'])} driving routes (08:00 weekday)",
            "Door-to-workplace travel times, transfers, walking minutes, and adult card fares",
        ],
        [
            "Master Plan 2019 Planning Areas, Train Exits, and Bus Stops",
            "Urban Redevelopment Authority and Land Transport Authority",
            "55 planning areas, train station exits, and bus stops",
            "Interactive map boundaries and transit access counts",
        ],
    ], columns=["Dataset", "Agency", "Coverage", "Used For"])
    st.dataframe(src_df, hide_index=True, width="stretch")

    st.write("")
    mc1, mc2 = st.columns(2)
    with mc1:
        with st.container(border=True):
            st.markdown("### Method")
            st.markdown(
                "- **True monthly cost:** rent plus fares plus travel time (plus car ownership when driving).\n"
                "- **Travel time cost:** `minutes divided by 60, times monthly trips, times hourly wage, times chosen percentage` (using 173 working hours per month).\n"
                "- **Single room rent:** `4-Room median rent divided by 3` (adjustable).\n"
                "- **Growth (base years 2020 to 2025):** latest 4-quarter average compared with base-year average (minimum 3 quarters each).\n"
                "- **Growth (base year 2026):** latest 2026 quarter compared with 2026 Quarter 1.\n"
                "- **Drivers:** within-flat-type Pearson correlation coefficient (from -1.00 to +1.00)."
            )
    with mc2:
        with st.container(border=True):
            st.markdown("### Cleaning and Limits")
            st.markdown(
                "- Trimmed trailing spaces on text columns (fixes extra space in Queenstown from 2016 Quarter 4).\n"
                "- Dropped suppressed cells with fewer than 20 rental approvals and kept the latest copy of 4 duplicated quarters.\n"
                "- Standardised Central and Central Area names and mapped all 27 contract town codes from the property information file.\n"
                "- The transaction-level rental file starts in January 2021; 2020 rents come from the official quarterly median-rent table.\n"
                "- Resale quarterly medians require at least 3 transactions per quarter to keep figures stable.\n"
                "- Tengah is excluded from best-value rankings because it has too few 2026 rentals."
            )

    st.write("")
    st.markdown("### Browse Cleaned Data Tables")
    clean_labels = [pair[0] for pair in CLEAN_TABLE_NAMES]
    label_to_file = {pair[0]: pair[1] for pair in CLEAN_TABLE_NAMES}
    chosen_label = st.selectbox("Choose a table", clean_labels)
    chosen_file = label_to_file[chosen_label]
    if os.path.exists(TABLES + chosen_file):
        tbl_df = pd.read_csv(TABLES + chosen_file)
        st.markdown(f"<p class='hint'>{chosen_label} — {len(tbl_df):,} rows</p>", unsafe_allow_html=True)
        st.dataframe(format_table_for_display(tbl_df), hide_index=True, width="stretch")


# ---------------------------------------------------------------- Footer
st.markdown(
    "<div class='footer-box'>Team Parallax  |  D6-Datathon  |  BuildingBloCS December Conference 2026  |  "
    "Public data from data.gov.sg and OneMap (Singapore Open Data Licence)  |  All amounts in Singapore dollars</div>",
    unsafe_allow_html=True,
)
