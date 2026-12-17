RENT COMPASS SG  -  HDB rents, explained
=======================================

HOW TO OPEN
1. Unzip the whole folder first (right-click the zip > Extract All). Do not open it from inside the zip.
2. Double-click  index.html . It opens in Chrome or Edge and works offline.
3. Keep the "media" folder next to index.html, or the video will not play.

WHAT IS INSIDE
  index.html               the website (everything is built in: data, charts, maps)
  media/explainer.mp4      the 2:47 explainer video (also plays inside the website, "Video" section)
  media/poster.jpg         the video's cover picture
  data/*.csv               the tables behind every number on the site (open in Excel or Google Sheets)
  data/SOURCES.txt         where each dataset comes from, and how the numbers were worked out
  python/                  all the Python code (pandas, Matplotlib, seaborn, Streamlit) that downloads the data,
                           works out every number, draws the charts and runs the tool as a Streamlit app.
                           Start with python/README.md.

HOW TO USE THE SITE (the video shows the same steps)
  1. "Best value": pick where you work (add a partner's workplace if you like).
  2. Set the monthly income and the share you will spend on rent. The quick-start buttons use MOM 2025 median pay by age.
  3. Choose a room or a whole flat, and MRT & bus or car.
  4. Everything updates at once: your best-value town, the cheapest-rent town, and the break-even value of your time.
  5. Tap any town on the map or in the list to see its rent, route, fare and travel time.
  6. "Rent growth": compare towns and flat types, and see which factors go with faster rises.

THE PYTHON VERSION (python/ folder)
  pip install -r requirements.txt, then:
    python q1_rent_growth.py      question 1: tables + charts (heatmap, map, trend, drivers)
    python q2_best_value.py       question 2: tables + charts (cost breakdown, cost map, best town by workplace)
    streamlit run app.py          the same tool as an app in your browser
  Full steps, data sources and how to put the app online: python/README.md.

THE SHORT ANSWERS (problem statement)
  Fastest rises: every town and flat type rose by more than 40% from 2021 to the last 12 months (+46% to +67%).
    Fastest: Pasir Ris Executive +66.8%, Jurong West Executive +66.3%, Jurong West 4-room +65.7%.
    Slowest: Central Area 3-room +45.6%. Most of the jump came in 2022-2023, then rents levelled off.
  What goes with it: distance from the city centre (correlation 0.76 within flat type, 76 town and flat-type pairs).
    Towns that started cheaper rose faster (-0.64); mature estates rose less (-0.47). Correlation is not proof of cause.
  Best value for a young renter: it depends on where you work. True monthly cost = rent + fares + travel time.
    Example (age 25-29, S$4,170 a month, a room, MRT & bus, time valued at half the wage):
    work in Tampines -> Pasir Ris S$1,304 a month; the cheapest room (Bukit Panjang, S$1,000 rent) costs S$1,814.
    See data/best_value_answer_25to29_room_mrt.csv for all seven workplaces.

WHAT CHANGED IN THIS VERSION (16 Dec 2026)
  HDB's quarterly median-rent file spells Queenstown "QUEENSTOWN " (with a space) from 2016-Q4 on, so the first
  version left Queenstown out of the growth answer. It is now included: 76 pairs instead of 73, distance r 0.76
  (was 0.75), starting rent -0.64 (was -0.62), mature estate -0.47 (was -0.45), national 4-room median S$3,500
  (was S$3,450). The fastest and slowest towns and every best-value answer stay the same. The website, the tables
  and the video use the corrected numbers.
