# Senegal Car Data
Application Streamlit : scraping Selenium, données brutes (Web Scraper), tableau de bord, base SQLite et formulaires d'évaluation.

## Structure
- `app.py` : interface (4 menus)
- `scraper.py` : scraping Selenium des deux sources
- `cleaning.py` : nombres, valeurs aberrantes, doublons
- `database.py` : base SQLite `cars.db`, tables `dakar_auto` et `gaaraas`
- `data/` : fichiers `*_raw.csv` (Web Scraper) et `*_clean.csv` (Selenium)
- `notebooks/` : code Selenium d'origine
- `requirements.txt`, `packages.txt` : dépendances Python et Chromium

## Lancer en local
    pip install -r requirements.txt
    streamlit run app.py

## Générer les données Gaaraas nettoyées
    python scraper.py gaaraas 100

## Remarque
Sur Streamlit Cloud, `cars.db` est temporaire : elle est reconstruite au démarrage à partir des CSV.
