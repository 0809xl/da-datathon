# D6-Datathon | Rent Compass Singapore (Team Parallax)

Interactive Streamlit dashboard and Python analysis covering **Singapore Housing and Development Board rental and resale markets from 2020 to 2026**, styled in a restrained editorial paper off-white, slate navy, and muted olive theme with squircle cards, Newsreader serif headings, IBM Plex Sans body text, and interactive town maps.

> **Problem statement:** Identify which towns and flat types have seen the fastest rental increases, what drives them, and where a young renter would find the best value. Support your answer with at least one additional dataset of your choice.

## 1. Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

If using the pre-built virtual environment on Chromebook Linux:

```bash
cd ~/da-datathon/RentCompassSG/python
~/da-datathon/.venv/bin/streamlit run app.py
```

Optional scripts (regenerate cleaned tables in `data/tables/` and static charts in `charts/`):

```bash
python3 clean_data.py
python3 q1_rent_growth.py
python3 q2_best_value.py
```

## 2. Files

| File / Folder | Role |
|---|---|
| `app.py` | Sidebar-free 3-tab Streamlit dashboard (`Best Value and Map`, `Rental and Resale Growth`, `Data and Method`) with all-ages income slider, rental/resale switch, 2020 to 2026 base years, and single- or two-town comparison |
| `common.py` | Shared olive/navy palette, CSV loader, clean table names, and interactive PyDeck town polygon map |
| `model.py` | True monthly cost, break-even rate, all-ages income lookup, rental and resale growth (2020 to 2026), national medians, and within-flat-type Pearson correlation coefficient |
| `clean_data.py` | Cleans raw official CSVs into tidy tables inside `data/tables/`, including `hdb_property_info.csv` (13,392 blocks; 1,179,156 residential dwelling units) |
| `q1_rent_growth.py` | Question 1 charts (fastest rises, town comparison, trend, driver scatter, and Pearson correlation bar chart) |
| `q2_best_value.py` | Question 2 charts and 7-workplace summary |
| `.streamlit/config.toml` | Warm paper off-white (`#F5F2EB`) theme, slate navy primary (`#1F354D`), `Newsreader` headings, `IBM Plex Sans` body |
| `assets/` | High-resolution Parallax logos (`parallax_logo.png`, `parallax_icon.png`, `parallax_favicon.png`) |
| `static/` | Optional folder for a licensed `BostonAngel.ttf` font file (see `static/README.txt`) |
| `DATATHON_PLAN_UPDATE.md` | Updated 2020 to 2026 dataset table matching the team's `Datathon Plan` Google Doc |
