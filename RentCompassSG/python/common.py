"""Shared paths, vibrant olive-navy palette, and chart/map helpers for D6-Datathon."""
import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pydeck as pdk
import seaborn as sns

TABLES = "data/tables/"
CHARTS = "charts/"
OFF_WHITE = "#F5F2EB"
CARD_WHITE = "#FCFBF8"

# Grounded editorial Navy Blue and Olive Green palette (no purple, no neon)
NAVY = "#1F354D"
NAVY_BRIGHT = "#315173"
OLIVE = "#4B6032"
OLIVE_BRIGHT = "#617A42"
TEAL = "#2F6460"
AMBER = "#B27B2B"
TERRACOTTA = "#A64B33"
STEEL = "#6F7D8B"
INK = "#1F201D"
MUTED = "#5C5850"

PALETTE = {
    "rent": NAVY,
    "fare": AMBER,
    "time": OLIVE,
    "car": STEEL,
    "best": OLIVE,
    "cheap": TERRACOTTA,
    "navy": NAVY,
    "navy_bright": NAVY_BRIGHT,
    "olive": OLIVE,
    "olive_bright": OLIVE_BRIGHT,
    "teal": TEAL,
    "amber": AMBER,
    "terracotta": TERRACOTTA,
    "ink": INK,
    "muted": MUTED,
    "outline": "#CBC4B6",
    "missing": "#DCD6CA",
}

HOME_NAMES = {
    "ROOM": "Single room (shared 4-room flat)",
    "2-ROOM": "2-Room flat",
    "3-ROOM": "3-Room flat",
    "4-ROOM": "4-Room flat",
    "5-ROOM": "5-Room flat",
    "EXECUTIVE": "Executive flat",
}

FLAT_NAMES = {
    "3-RM": "3-Room",
    "4-RM": "4-Room",
    "5-RM": "5-Room",
    "EXEC": "Executive",
}

FLAT_COLOURS = {
    "3-Room": OLIVE,
    "4-Room": NAVY_BRIGHT,
    "5-Room": AMBER,
    "Executive": TERRACOTTA,
}

DRIVER_LABELS = {
    "km_to_cbd": "Distance from Central Business District (kilometres)",
    "cbd_min": "Public transport commute to Central Business District (minutes)",
    "base": "Starting price or rent in base year (Singapore dollars)",
    "flat_age": "Median flat age (years)",
    "mature": "Mature estate (1 means mature, 0 means non-mature)",
    "mrt_lrt_stations": "Mass Rapid Transit and Light Rail Transit stations",
    "bus_stops_per_km2": "Bus stops per square kilometre",
    "total_dwelling_units": "Total residential dwelling units in town",
}

# Clean full-word names for the Data Explorer dropdown (no .csv extension, no short forms)
CLEAN_TABLE_NAMES = [
    ("Quarterly Median Rent by Town and Flat Type (2020 to 2026)", "quarterly_rent_2020_2026.csv"),
    ("Yearly Average Median Rent (2020 to 2026)", "rent_yearly_2020_2026.csv"),
    ("Current 2026 Rent by Town and Flat Type", "rent_2026.csv"),
    ("Rental Approvals by Year (2021 to 2026)", "rent_approvals_yearly.csv"),
    ("Quarterly Median Resale Price (2020 to 2026)", "resale_quarterly_2020_2026.csv"),
    ("Yearly Median Resale Price and Flat Age (2020 to 2026)", "resale_2020_2026.csv"),
    ("Ministry of Manpower Median Income by Age (2020 to 2025)", "income_2020_2025.csv"),
    ("Public Transport Commutes (OneMap)", "commute_pt.csv"),
    ("Driving Commutes (OneMap)", "commute_car.csv"),
    ("Town Facts, Dwelling Supply, and Transit Access", "towns.csv"),
    ("Workplace Hubs", "workplaces.csv"),
    ("Full Historical Quarterly Median Rent (2005 to 2026)", "quarterly_rent.csv"),
]


def set_chart_style():
    sns.set_theme(style="whitegrid")
    plt.rcParams["figure.facecolor"] = CARD_WHITE
    plt.rcParams["axes.facecolor"] = CARD_WHITE
    plt.rcParams["axes.edgecolor"] = "#D5CEC0"
    plt.rcParams["axes.linewidth"] = 0.85
    plt.rcParams["grid.color"] = "#E6E1D6"
    plt.rcParams["grid.linewidth"] = 0.75
    plt.rcParams["text.color"] = INK
    plt.rcParams["axes.labelcolor"] = INK
    plt.rcParams["axes.titlecolor"] = INK
    plt.rcParams["axes.titleweight"] = "bold"
    plt.rcParams["xtick.color"] = MUTED
    plt.rcParams["ytick.color"] = MUTED


def money(value):
    return f"S${value:,.0f}"


def load_tables():
    workplaces = pd.read_csv(TABLES + "workplaces.csv")
    # Expand "(CBD)" to full wording in workplace labels
    workplaces["label"] = workplaces["label"].apply(
        lambda s: str(s).replace("(CBD)", "(Central Business District)")
    )
    tables = {
        "rent_2026": pd.read_csv(TABLES + "rent_2026.csv"),
        "rent_approvals_yearly": pd.read_csv(TABLES + "rent_approvals_yearly.csv"),
        "rent_yearly": pd.read_csv(TABLES + "rent_yearly_2020_2026.csv"),
        "quarterly": pd.read_csv(TABLES + "quarterly_rent.csv"),
        "quarterly_2020": pd.read_csv(TABLES + "quarterly_rent_2020_2026.csv"),
        "resale_quarterly": pd.read_csv(TABLES + "resale_quarterly.csv"),
        "resale_2020": pd.read_csv(TABLES + "resale_2020_2026.csv"),
        "resale_age": pd.read_csv(TABLES + "resale_age.csv"),
        "workplaces": workplaces,
        "commute_pt": pd.read_csv(TABLES + "commute_pt.csv"),
        "commute_car": pd.read_csv(TABLES + "commute_car.csv"),
        "towns": pd.read_csv(TABLES + "towns.csv"),
        "income": pd.read_csv(TABLES + "income_2025.csv"),
        "income_2020": pd.read_csv(TABLES + "income_2020_2025.csv"),
        "outline": pd.read_csv(TABLES + "sg_outline.csv"),
    }
    return tables


def blend_colour(t, c_low, c_mid, c_high):
    """Blend smoothly between three RGB colours for t in [0, 1]."""
    if t < 0:
        t = 0.0
    if t > 1:
        t = 1.0
    if t <= 0.5:
        u = t * 2.0
        r = int(c_low[0] + u * (c_mid[0] - c_low[0]))
        g = int(c_low[1] + u * (c_mid[1] - c_low[1]))
        b = int(c_low[2] + u * (c_mid[2] - c_low[2]))
    else:
        u = (t - 0.5) * 2.0
        r = int(c_mid[0] + u * (c_high[0] - c_mid[0]))
        g = int(c_mid[1] + u * (c_high[1] - c_mid[1]))
        b = int(c_mid[2] + u * (c_high[2] - c_mid[2]))
    return [r, g, b, 212]


def build_interactive_map(outline, towns, value_dict, tooltip_dict, mode="cost",
                          highlight_dict=None, work_point=None, height=460):
    """Build an interactive PyDeck map with each town polygon clearly colour-coded.

    mode = "cost":   olive green (lowest / best value) -> amber -> terracotta (highest)
    mode = "growth": navy blue (slowest) -> amber -> terracotta (fastest)
    """
    if mode == "growth":
        c_low = (31, 53, 77)      # deep slate navy
        c_mid = (222, 198, 146)   # warm parchment sand
        c_high = (166, 75, 51)    # muted clay terracotta
    else:
        c_low = (75, 96, 50)      # muted botanical olive
        c_mid = (222, 198, 146)   # warm parchment sand
        c_high = (166, 75, 51)    # muted clay terracotta

    valid_vals = [float(v) for v in value_dict.values() if pd.notnull(v)]
    v_min = min(valid_vals) if len(valid_vals) > 0 else 0.0
    v_max = max(valid_vals) if len(valid_vals) > 0 else 1.0
    span = v_max - v_min
    if span <= 0:
        span = 1.0

    poly_rows = []
    for ring_id, part in outline.groupby("ring_id"):
        t_name = str(part.iloc[0]["town"])
        if t_name == "nan":
            t_name = ""
        coords = [[float(r["lon"]), float(r["lat"])] for i, r in part.iterrows()]

        if t_name != "" and t_name in value_dict and pd.notnull(value_dict[t_name]):
            norm = (float(value_dict[t_name]) - v_min) / span
            fill = blend_colour(norm, c_low, c_mid, c_high)
            line = [255, 255, 255, 235]
            line_w = 80
            if highlight_dict is not None and t_name in highlight_dict:
                line = highlight_dict[t_name]
                line_w = 270
            tip = tooltip_dict[t_name] if t_name in tooltip_dict else t_name
            title = t_name
        elif t_name != "":
            fill = [207, 201, 190, 175]
            line = [252, 251, 248, 215]
            line_w = 60
            tip = tooltip_dict[t_name] if t_name in tooltip_dict else "Outside current filter or too few transactions"
            title = t_name
        else:
            fill = [226, 221, 211, 115]
            line = [245, 242, 235, 165]
            line_w = 35
            tip = "Non-public-housing planning area"
            title = "Singapore"

        poly_rows.append({
            "polygon": coords,
            "fill": fill,
            "line": line,
            "line_w": line_w,
            "title": title,
            "tip": tip,
        })

    poly_layer = pdk.Layer(
        "PolygonLayer",
        data=pd.DataFrame(poly_rows),
        get_polygon="polygon",
        get_fill_color="fill",
        get_line_color="line",
        get_line_width="line_w",
        line_width_min_pixels=1,
        filled=True,
        stroked=True,
        pickable=True,
        auto_highlight=True,
        highlight_color=[31, 53, 77, 75],
    )

    # Full town names (no abbreviations)
    label_rows = []
    for i, row in towns.iterrows():
        t_name = row["town"]
        if t_name in value_dict and pd.notnull(value_dict[t_name]):
            label_rows.append({
                "lon": float(row["lon"]),
                "lat": float(row["lat"]),
                "text": t_name,
            })

    text_layer = pdk.Layer(
        "TextLayer",
        data=pd.DataFrame(label_rows),
        get_position="[lon, lat]",
        get_text="text",
        get_size=9.5,
        get_color=[31, 32, 29, 240],
        background=True,
        get_background_color=[252, 251, 248, 200],
        background_padding=[3, 1],
        get_alignment_baseline="'center'",
    )

    layers = [poly_layer]
    if len(label_rows) > 0:
        layers.append(text_layer)

    if work_point is not None:
        w_lon, w_lat, w_label = work_point
        wp_df = pd.DataFrame([{
            "lon": float(w_lon),
            "lat": float(w_lat),
            "title": "Workplace: " + w_label,
            "tip": "Selected workplace hub",
            "text": "Workplace",
        }])
        wp_dot = pdk.Layer(
            "ScatterplotLayer",
            data=wp_df,
            get_position="[lon, lat]",
            get_radius=620,
            get_fill_color=[31, 53, 77, 255],
            get_line_color=[255, 255, 255, 255],
            line_width_min_pixels=2.5,
            stroked=True,
            pickable=True,
        )
        wp_lbl = pdk.Layer(
            "TextLayer",
            data=wp_df,
            get_position="[lon, lat]",
            get_text="text",
            get_size=9.5,
            get_color=[255, 255, 255, 255],
            background=True,
            get_background_color=[31, 53, 77, 240],
            background_padding=[4, 2],
            get_pixel_offset=[0, -18],
        )
        layers.append(wp_dot)
        layers.append(wp_lbl)

    view = pdk.ViewState(latitude=1.354, longitude=103.822, zoom=10.55, pitch=0)
    deck = pdk.Deck(
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        initial_view_state=view,
        layers=layers,
        tooltip={
            "html": "<b>{title}</b><br/>{tip}",
            "style": {
                "backgroundColor": "#1F354D",
                "color": "#FCFBF8",
                "fontFamily": "IBM Plex Sans, sans-serif",
                "fontSize": "12px",
                "borderRadius": "10px",
                "padding": "8px 12px",
            },
        },
        height=height,
    )
    return deck, v_min, v_max


def colorbar_html(title_text, v_min, v_max, mode="cost", is_money=True, height=460):
    """Vertical colour bar card placed beside the interactive PyDeck map."""
    if mode == "growth":
        grad = "linear-gradient(180deg, #A64B33 0%, #DEC692 50%, #1F354D 100%)"
        top_sub, mid_sub, bot_sub = "Highest", "Middle", "Lowest"
    else:
        grad = "linear-gradient(180deg, #A64B33 0%, #DEC692 50%, #4B6032 100%)"
        top_sub, mid_sub, bot_sub = "Highest", "Middle", "Lowest"

    v_mid = (v_min + v_max) / 2.0
    if is_money:
        s_max = f"S${v_max:,.0f}"
        s_mid = f"S${v_mid:,.0f}"
        s_min = f"S${v_min:,.0f}"
    else:
        s_max = f"{v_max:+.1f}%"
        s_mid = f"{v_mid:+.1f}%"
        s_min = f"{v_min:+.1f}%"

    return f"""
    <div class="colorbar-card" style="height:{height}px;">
        <div class="colorbar-title">{title_text}</div>
        <div class="colorbar-body">
            <div class="colorbar-grad" style="background:{grad};"></div>
            <div class="colorbar-labels">
                <span>{s_max}<small>{top_sub}</small></span>
                <span>{s_mid}<small>{mid_sub}</small></span>
                <span>{s_min}<small>{bot_sub}</small></span>
            </div>
        </div>
        <div class="colorbar-foot">Grey means no data or outside filter</div>
    </div>
    """


def draw_town_map(ax, fig, outline, towns, value_dict, cmap_name, bar_label, title_text,
                  highlight_dict=None, work_point=None, label_towns=None):
    """Static Matplotlib map used by standalone CLI scripts."""
    fig.patch.set_facecolor(OFF_WHITE)
    ax.set_facecolor(OFF_WHITE)

    for ring_id, part in outline.groupby("ring_id"):
        ax.plot(part["lon"], part["lat"], color=PALETTE["outline"], linewidth=0.8)

    has_x, has_y, has_v, miss_x, miss_y = [], [], [], [], []
    for i, row in towns.iterrows():
        t_name = row["town"]
        if t_name in value_dict and pd.notnull(value_dict[t_name]):
            has_x.append(row["lon"])
            has_y.append(row["lat"])
            has_v.append(value_dict[t_name])
        else:
            miss_x.append(row["lon"])
            miss_y.append(row["lat"])

    if len(miss_x) > 0:
        ax.scatter(miss_x, miss_y, color=PALETTE["missing"], s=110, edgecolors="#b8b2a6", linewidth=0.6)
    if len(has_x) > 0:
        sc = ax.scatter(has_x, has_y, c=has_v, cmap=cmap_name, s=170, edgecolors=INK, linewidth=0.7)
        cb = fig.colorbar(sc, ax=ax, orientation="horizontal", fraction=0.05, pad=0.16, shrink=0.7)
        cb.set_label(bar_label)

    if highlight_dict is not None:
        for t_name, ring_colour in highlight_dict.items():
            match = towns[towns["town"] == t_name]
            if len(match) > 0:
                lon, lat = match.iloc[0]["lon"], match.iloc[0]["lat"]
                ax.scatter([lon], [lat], s=320, facecolors="none", edgecolors=ring_colour, linewidth=2.6)
                ax.text(lon + 0.008, lat + 0.008, t_name, fontsize=8.5, color=ring_colour, fontweight="bold")

    if label_towns is not None:
        for t_name in label_towns:
            if highlight_dict is not None and t_name in highlight_dict:
                continue
            match = towns[towns["town"] == t_name]
            if len(match) > 0:
                ax.text(match.iloc[0]["lon"] + 0.006, match.iloc[0]["lat"] + 0.005, t_name, fontsize=7.5, color=INK)

    if work_point is not None:
        w_lon, w_lat, w_label = work_point
        ax.scatter([w_lon], [w_lat], marker="*", s=340, color=NAVY, edgecolors="white", linewidth=0.8)
        ax.text(w_lon + 0.009, w_lat - 0.012, "Workplace: " + w_label, fontsize=8.5, color=NAVY, fontweight="bold")

    ax.set_xlim(103.61, 104.04)
    ax.set_ylim(1.23, 1.48)
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    ax.set_title(title_text)
    ax.grid(False)


def save_chart(fig, filename):
    os.makedirs(CHARTS, exist_ok=True)
    path = CHARTS + filename
    fig.savefig(path, facecolor=fig.get_facecolor(), dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("  chart:", path)
