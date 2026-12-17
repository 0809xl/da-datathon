# D6-Datathon | Rent Compass Singapore (Team Parallax)

**BuildingBloCS December Conference 2026 Datathon** submission analyzing Singapore Housing and Development Board rental and resale trends (2020 to 2026), their drivers, and where renters find the lowest true monthly cost.

> **Problem statement:** Identify which towns and flat types have seen the fastest rental increases, what drives them, and where a young renter would find the best value. Support your answer with at least one additional dataset of your choice.

## Quick Start (Streamlit App)

```bash
cd RentCompassSG/python
pip install -r requirements.txt
streamlit run app.py
```

The interactive app includes:
- **Best Value and Map:** All-ages income slider (15 to 75 years, mapped to all 10 official Ministry of Manpower 2025 age bands), solo/couple toggle, workplace selection, public transport or private car routing, interactive town polygon map, inline budget and commute editor, and town inspection card (including residential dwelling supply, commercial blocks, and market/hawker blocks).
- **Rental and Resale Growth:** Switch between **Rental houses** and **Resale houses**, pick any base year from **2020 to 2026**, view highest and lowest changes, compare one or two desired towns against the Singapore median, explore the interactive map and trend charts, and inspect within-flat-type **Pearson correlation coefficients**.
- **Data and Method:** Official dataset overview, methodology, cleaning notes, and a full-word previewer for all 12 cleaned tables.

## Repository Contents

| Path | Description |
|---|---|
| `RentCompassSG/python/` | Edited Streamlit application, data cleaning pipeline, analysis scripts, charts, and documentation (see `RentCompassSG/python/README.md`) |
| `RentCompassSG/python/DATATHON_PLAN_UPDATE.md` | Full 2020 to 2026 official dataset table (matches the team's `Datathon Plan` Google Doc) |
| `RentCompassSG/index.html` | Standalone offline HTML companion site |
| `RentCompassSG/media/explainer.mp4` | Explainer video for the project |

## Regenerate Cleaned Tables and Charts

```bash
cd RentCompassSG/python
python3 clean_data.py
python3 q1_rent_growth.py
python3 q2_best_value.py
```

## Data Sources

All data comes from official Singapore government agencies via `data.gov.sg` and Singapore Land Authority OneMap under the Singapore Open Data Licence v1.0, including Housing and Development Board quarterly median rents, rental approvals, resale flat prices, and property information (13,392 blocks; 1,179,156 residential dwelling units), Ministry of Manpower median income by age and sex, Urban Redevelopment Authority Master Plan 2019 planning areas, Land Transport Authority transit exits and bus stops, and OneMap routing.
