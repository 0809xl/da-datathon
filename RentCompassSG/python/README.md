# D6-Datathon | Rent Compass Singapore (Team Parallax)

BuildingBloCS December Conference 2026 Datathon project analyzing Singapore Housing and Development Board rental and resale prices (2020 to 2026), their drivers, and where renters find the best value.

Live app: https://d6-datathon.streamlit.app/

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

To rebuild the cleaned CSV tables in `data/tables/` from `raw/`:

```bash
python3 clean_data.py
```

## Files

| File / Folder | Purpose |
|---|---|
| `app.py` | Main 3-tab Streamlit app |
| `clean_data.py` | Cleans the raw CSV files into `data/tables/` |
| `model.py` | Calculates true monthly cost, growth, and Pearson correlation |
| `helpers.py` | Shared colours, data loader, table formatter, and interactive map |
| `plots.py` | Matplotlib and Seaborn charts |
| `style.css` | Page colours, fonts, centered layout, and locked table styling |
| `.streamlit/config.toml` | Streamlit theme settings |
| `assets/` | Parallax logo and browser tab icon |
| `raw/` | Raw official CSV datasets used by `clean_data.py` |
| `data/tables/` | Cleaned CSV tables read by the app |
