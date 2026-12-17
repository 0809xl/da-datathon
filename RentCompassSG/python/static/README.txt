Boston Angel is a commercial display serif font (not hosted on Google Fonts).
If your team has a licensed BostonAngel.ttf or BostonAngel.otf font file:

1. Copy it into this static/ folder (e.g. static/BostonAngel.ttf).
2. Uncomment the [server] and [[theme.fontFaces]] lines in .streamlit/config.toml.
3. Restart `streamlit run app.py`.

Until then, headers automatically check for Boston Angel installed on your device
and fall back to DM Serif Display (a close free Google Font match), paired with
Poppins for normal text.
