# Shared colours, data loader, table formatter, and interactive map
import numpy as np
import pandas as pd
import pydeck as pdk
import model

TABLES = "data/tables/"

# Team Parallax brand colours
OFF_WHITE = "#F2F0EF"
CARD_WHITE = "#FAF9F8"
OFF_BLACK = "#202020"
SAPPHIRE = "#367FC9"
SAPPHIRE_DARK = "#245D99"
SAPPHIRE_LIGHT = "#7FAAD6"
APRICOT = "#E5A071"
APRICOT_MID = "#D48049"
APRICOT_DARK = "#B8622E"
GREY = "#8C8884"
MUTED = "#575553"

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
    "3-Room": OFF_BLACK,
    "4-Room": SAPPHIRE,
    "5-Room": APRICOT,
    "Executive": APRICOT_DARK,
}

# Two-line labels for horizontal correlation chart
DRIVER_LABELS = {
    "km_to_cbd": "Distance from Central Business\nDistrict (kilometres)",
    "cbd_min": "Public transport commute to Central\nBusiness District (minutes)",
    "base": "Starting monthly rent in\nbase year (Singapore dollars)",
    "flat_age": "Median flat age (years)",
    "mature": "Mature estate (1 means mature,\n0 means non-mature)",
    "mrt_lrt_stations": "Mass Rapid Transit and\nLight Rail Transit stations",
    "bus_stops_per_km2": "Bus stops per square kilometre",
    "total_dwelling_units": "Total residential dwelling\nunits in town",
}

# Clean names for the Data Explorer dropdown (no .csv extension)
TABLE_LIST = [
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

# Readable column headers for the Data Explorer
COL_NAMES = {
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

FLAT_CELLS = {
    "2-RM": "2-Room", "3-RM": "3-Room", "4-RM": "4-Room", "5-RM": "5-Room", "EXEC": "Executive",
    "1-ROOM": "1-Room", "2-ROOM": "2-Room", "3-ROOM": "3-Room", "4-ROOM": "4-Room",
    "5-ROOM": "5-Room", "EXECUTIVE": "Executive",
}

# Small pixel shifts so nearby town names do not overlap on the map
LABEL_OFFSETS = {
    "Bishan": [-14, -2], "Serangoon": [14, 0], "Toa Payoh": [0, -6],
    "Kallang/Whampoa": [-16, 2], "Geylang": [16, 0], "Woodlands": [-16, 4],
    "Sembawang": [16, -6], "Choa Chu Kang": [-14, -8], "Bukit Panjang": [18, 6],
    "Bukit Batok": [14, -8], "Jurong East": [6, 12], "Jurong West": [-16, 6],
    "Punggol": [12, -8], "Sengkang": [-8, -2], "Hougang": [4, 6],
    "Queenstown": [-10, 0], "Bukit Merah": [-10, 10], "Central Area": [14, 2],
    "Bedok": [10, -2], "Marine Parade": [8, 8],
}


def money(value):
    return f"S${value:,.0f}"


def signed_money(value):
    if value >= 0:
        return f"+S${np.abs(value):,.0f}"
    return f"-S${np.abs(value):,.0f}"


def driver_text(key, market, one_line=True):
    if key == "base" and market == "resale":
        text = "Starting resale price in\nbase year (Singapore dollars)"
    else:
        text = DRIVER_LABELS[key]
    if one_line:
        return text.replace("\n", " ")
    return text


def load_data():
    wp = pd.read_csv(TABLES + "workplaces.csv")
    wp["label"] = wp["label"].apply(lambda s: str(s).replace("(CBD)", "(Central Business District)"))
    return {
        "rent_2026": pd.read_csv(TABLES + "rent_2026.csv"),
        "rent_approvals": pd.read_csv(TABLES + "rent_approvals_yearly.csv"),
        "rent_yearly": pd.read_csv(TABLES + "rent_yearly_2020_2026.csv"),
        "quarterly": pd.read_csv(TABLES + "quarterly_rent.csv"),
        "resale_quarterly": pd.read_csv(TABLES + "resale_quarterly.csv"),
        "resale_yearly": pd.read_csv(TABLES + "resale_2020_2026.csv"),
        "resale_age": pd.read_csv(TABLES + "resale_age.csv"),
        "workplaces": wp,
        "commute_pt": pd.read_csv(TABLES + "commute_pt.csv"),
        "commute_car": pd.read_csv(TABLES + "commute_car.csv"),
        "towns": pd.read_csv(TABLES + "towns.csv"),
        "income": pd.read_csv(TABLES + "income_2025.csv"),
        "outline": pd.read_csv(TABLES + "sg_outline.csv"),
    }


def expand_table(df):
    # Replace coded values and short column names with full words
    out = df.copy()
    if "flat_type" in out.columns:
        out["flat_type"] = out["flat_type"].apply(lambda v: FLAT_CELLS[str(v)] if str(v) in FLAT_CELLS else str(v))
    if "quarter" in out.columns:
        out["quarter"] = out["quarter"].apply(lambda v: model.format_quarter(str(v)))
    if "mature" in out.columns:
        out["mature"] = out["mature"].apply(lambda v: "Mature" if int(v) == 1 else "Non-mature")
    if "label" in out.columns:
        out["label"] = out["label"].apply(lambda v: str(v).replace("(CBD)", "(Central Business District)"))

    new_cols = []
    for c in out.columns:
        new_cols.append(COL_NAMES[c] if c in COL_NAMES else c.replace("_", " "))
    out.columns = new_cols
    return out


def format_number(val, col_name):
    if val != val or val is None:
        return "-"
    num = float(val)
    is_whole = np.abs(num - np.round(num)) < 0.0001
    if col_name in ["Year", "Median lease start year"]:
        return str(int(np.round(num)))
    if col_name in ["Latitude", "Longitude"]:
        return f"{num:.4f}"
    if "(Singapore dollars)" in col_name:
        if is_whole:
            return f"S${int(np.round(num)):,}"
        return f"S${num:,.2f}"
    if is_whole:
        return f"{int(np.round(num)):,}"
    if np.abs(num * 10 - np.round(num * 10)) < 0.0001:
        return f"{num:,.1f}"
    return f"{num:,.2f}"


def table_to_html(df, wrap=False):
    # Turn DataFrame into a plain read-only HTML table (columns cannot be dragged or resized)
    if len(df) == 0:
        return '<div class="tbl-wrap"><p class="tbl-empty">No matching rows.</p></div>'

    shown = df.copy()
    num_cols = list(shown.select_dtypes(include="number").columns)
    for col in num_cols:
        shown[col] = shown[col].apply(lambda v: format_number(v, col))

    cls = "tbl-wrap wrap" if wrap else "tbl-wrap"
    return f'<div class="{cls}">' + shown.to_html(index=False, border=0) + "</div>"


def blend_rgb(t, low, mid, high):
    # Mix three RGB colours smoothly from 0 to 1
    if t < 0:
        t = 0.0
    if t > 1:
        t = 1.0
    if t <= 0.5:
        u = t * 2.0
        a, b = low, mid
    else:
        u = (t - 0.5) * 2.0
        a, b = mid, high
    return [
        int(a[0] + u * (b[0] - a[0])),
        int(a[1] + u * (b[1] - a[1])),
        int(a[2] + u * (b[2] - a[2])),
        215,
    ]


def split_lines(text):
    parts = [p.strip() for p in str(text).split("\n") if p.strip() != ""]
    while len(parts) < 4:
        parts.append("")
    return parts[0], parts[1], parts[2], parts[3]


def make_map(outline, towns, values, tips, highlights=None, work_point=None, height=445):
    # Interactive PyDeck map: Sapphire (low) -> Off White (mid) -> Apricot (high)
    c_low = (54, 127, 201)
    c_mid = (242, 240, 239)
    c_high = (214, 130, 74)

    nums = [float(v) for v in values.values() if v is not None]
    v_min = min(nums) if len(nums) > 0 else 0.0
    v_max = max(nums) if len(nums) > 0 else 1.0
    span = v_max - v_min
    if span <= 0:
        span = 1.0

    polys = []
    for ring_id, part in outline.groupby("ring_id"):
        town = str(part.iloc[0]["town"])
        if town == "nan":
            town = ""
        coords = [[float(r["lon"]), float(r["lat"])] for i, r in part.iterrows()]

        if town != "" and town in values and values[town] is not None:
            fill = blend_rgb((float(values[town]) - v_min) / span, c_low, c_mid, c_high)
            line, width = [255, 255, 255, 235], 80
            if highlights is not None and town in highlights:
                line, width = highlights[town], 270
            tip = tips[town] if town in tips else ""
            title = town
        elif town != "":
            fill, line, width = [208, 204, 200, 175], [250, 249, 248, 220], 60
            tip = tips[town] if town in tips else "Outside current filter or too few records"
            title = town
        else:
            fill, line, width = [225, 222, 219, 115], [242, 240, 239, 165], 35
            tip, title = "Non-public-housing planning area", "Singapore"

        l1, l2, l3, l4 = split_lines(tip)
        polys.append({
            "polygon": coords, "fill": fill, "line": line, "width": width,
            "title": title, "line1": l1, "line2": l2, "line3": l3, "line4": l4,
        })

    layers = [pdk.Layer(
        "PolygonLayer", data=pd.DataFrame(polys),
        get_polygon="polygon", get_fill_color="fill", get_line_color="line",
        get_line_width="width", line_width_min_pixels=1,
        filled=True, stroked=True, pickable=True,
        auto_highlight=True, highlight_color=[32, 32, 32, 65],
    )]

    labels = []
    for i, row in towns.iterrows():
        t = row["town"]
        if t in values and values[t] is not None:
            off = LABEL_OFFSETS[t] if t in LABEL_OFFSETS else [0, 0]
            labels.append({"lon": float(row["lon"]), "lat": float(row["lat"]), "text": t, "offset": off})

    if len(labels) > 0:
        layers.append(pdk.Layer(
            "TextLayer", data=pd.DataFrame(labels),
            get_position="[lon, lat]", get_text="text", get_size=8.5,
            get_pixel_offset="offset", get_color=[32, 32, 32, 242],
            background=True, get_background_color=[250, 249, 248, 210],
            background_padding=[2, 0], get_alignment_baseline="'center'",
        ))

    if work_point is not None:
        wp_df = pd.DataFrame([{
            "lon": float(work_point[0]), "lat": float(work_point[1]),
            "title": "Workplace: " + work_point[2],
            "line1": "Selected workplace hub", "line2": "", "line3": "", "line4": "",
            "text": "Workplace",
        }])
        layers.append(pdk.Layer(
            "ScatterplotLayer", data=wp_df, get_position="[lon, lat]", get_radius=620,
            get_fill_color=[32, 32, 32, 255], get_line_color=[255, 255, 255, 255],
            line_width_min_pixels=2.5, stroked=True, pickable=True,
        ))
        layers.append(pdk.Layer(
            "TextLayer", data=wp_df, get_position="[lon, lat]", get_text="text",
            get_size=9, get_color=[255, 255, 255, 255], background=True,
            get_background_color=[32, 32, 32, 242], background_padding=[4, 2],
            get_pixel_offset=[0, -18],
        ))

    # Keep HTML tags only in the template; data fields are plain text
    tooltip = {
        "html": "<b>{title}</b><div><b>{line1}</b></div><div>{line2}</div><div>{line3}</div><div>{line4}</div>",
        "style": {
            "backgroundColor": OFF_BLACK, "color": OFF_WHITE,
            "fontFamily": "IBM Plex Sans, sans-serif", "fontSize": "12px",
            "lineHeight": "1.45", "borderRadius": "10px", "padding": "9px 13px",
            "maxWidth": "255px", "whiteSpace": "normal", "zIndex": "9999",
            "pointerEvents": "none",
        },
    }
    view = pdk.ViewState(latitude=1.354, longitude=103.822, zoom=10.55, pitch=0)
    deck = pdk.Deck(
        map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json",
        initial_view_state=view, layers=layers, tooltip=tooltip, height=height,
    )
    return deck, v_min, v_max


def colorbar_html(title, v_min, v_max, is_money=True, height=445):
    v_mid = (v_min + v_max) / 2
    if is_money:
        hi, mid, lo = money(v_max), money(v_mid), money(v_min)
    else:
        hi, mid, lo = f"{v_max:+.1f}%", f"{v_mid:+.1f}%", f"{v_min:+.1f}%"
    grad = "linear-gradient(180deg, #D6824A 0%, #E5A071 22%, #F2F0EF 50%, #367FC9 100%)"
    return f"""
    <div class="colorbar" style="height:{height}px;">
        <div class="cb-title">{title}</div>
        <div class="cb-body">
            <div class="cb-grad" style="background:{grad};"></div>
            <div class="cb-labels">
                <span>{hi}<small>Highest</small></span>
                <span>{mid}<small>Middle</small></span>
                <span>{lo}<small>Lowest</small></span>
            </div>
        </div>
        <div class="cb-foot">Grey means no data or outside filter</div>
    </div>"""
