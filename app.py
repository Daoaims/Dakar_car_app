import streamlit as st
import ui
from scraper import scrape
from cleaning import clean
from database import init_db, read_table, save

# >>> A REMPLACER par les liens de vos deux formulaires <<<
KOBO_URL = "https://ee.kobotoolbox.org/x/W0divRRN"
GOOGLE_URL = "https://forms.gle/RvYidSRLcQE9o33T7"

SOURCES = {"Dakar-Auto": "dakar_auto", "Gaaraas": "gaaraas"}

st.set_page_config(page_title="Senegal Car Data", page_icon="🚗", layout="wide")
@st.cache_resource
def start():
    init_db()          # une seule fois par démarrage, pas à chaque clic

@st.cache_data(show_spinner=False)
def load(table):
    return read_table(table)    # lecture de la base mise en cache

start()
st.markdown(ui.CSS, unsafe_allow_html=True)
PAGES = ["Home", "User guide", "Scrape data", "Download raw data", "Dashboard", "Evaluate the app"]

def go_to(page):
    st.session_state.menu = page

st.session_state.setdefault("menu", "Home")
st.session_state.menu = st.session_state.menu or "Home"
logo, nav = st.columns([1, 4])
logo.markdown("### 🚗 Car**Data**")
nav.segmented_control("Menu", PAGES, key="menu", label_visibility="collapsed")
menu = st.session_state.menu or "Home"

if menu == "Home":
    st.markdown(ui.HERO, unsafe_allow_html=True)
    st.write("")
    for col, page, icon in zip(st.columns(5), PAGES[1:], ["📖", "🔎", "⬇️", "📊", "📝"]):
        col.button(f"{icon} {page}", on_click=go_to, args=(page,), type="primary", width="stretch")

elif menu == "User guide":
    st.header("User guide")
    st.write("This application collects car listings in Senegal from two websites, "
             "Dakar-Auto and Gaaraas, and lets you explore them. Use the menu at the top to move between pages.")
    with st.expander("How the application works", expanded=True):
        st.markdown("""
1. **Collection.** Selenium opens each website page by page and reads every listing (brand, model, year, price, mileage...).
2. **Cleaning.** Texts such as "5 500 000 F CFA" become numbers, impossible values are removed and duplicates are deleted.
3. **Storage.** The clean data is stored in a SQL database with one table per source (`dakar_auto` and `gaaraas`).
4. **Display.** The dashboard reads the database, so every new scraping is added to it automatically.
""")
    with st.expander("Scrape data"):
        st.markdown("""
1. Choose the **source** (Dakar-Auto or Gaaraas).
2. Enter the **first page** and the **number of pages** to scrape.
3. Click **Start scraping** and wait for the progress bar to finish.
4. The new listings are shown in a table, saved in the database and available as a CSV file.

*Tip: start with 1 or 2 pages. Each page takes a few seconds, and a website may be temporarily unavailable.*
""")
    with st.expander("Download raw data"):
        st.write("Download the raw, uncleaned files collected with the Web Scraper Chrome extension, one per source. "
                 "They are given as collected, with duplicates and original formats.")
    with st.expander("Dashboard"):
        st.markdown("""
Choose a **source**, then optionally filter by **brand**. All widgets update together.
- **Top 10 brands**: the most frequent brands.
- **Price and listings by year**: median price (green) and number of listings (red) per year of the car.
- **Automatic gearbox**: percentage of automatic cars.
- **Total listings, median price, median mileage**: key figures with their evolution by year.
- **Gearbox and fuel type (or region)**: distribution of listings.
- **See the data**: the table behind the charts.
""")
    with st.expander("Evaluate the app"):
        st.write("Give us your feedback with the Kobo form or the Google form. It takes about 5 to 10 minutes.")
    with st.expander("Good to know"):
        st.markdown("""
- Prices are in **F CFA** and mileage in **km**.
- Empty values mean the information was missing or invalid in the listing.
- The database is rebuilt when the application restarts; download your scraped data if you want to keep it.
""")

elif menu == "Scrape data":
    name = st.selectbox("Source", SOURCES)
    first = st.number_input("First page", 1, 3000, 1)
    count = st.number_input("Number of pages", 1, 100, 2)
    if st.button("Start scraping"):
        bar = st.progress(0.0)
        try:
            df = clean(scrape(SOURCES[name], int(first), int(first + count - 1), bar.progress))
        except Exception as error:
            st.error(f"Scraping failed: {error}")
        else:
            if df.empty:
                st.warning("No data found (site unavailable, blocked or changed).")
            else:
                save(df, SOURCES[name])
                load.clear()   # le dashboard relira les nouvelles données
                st.success(f"{len(df)} listings scraped and saved to the database.")
                st.dataframe(df)
                st.download_button("Download CSV", df.to_csv(index=False), f"{SOURCES[name]}_scraped.csv")

elif menu == "Download raw data":
    st.write("Raw (uncleaned) data collected with the Web Scraper Chrome extension.")
    for name, key in SOURCES.items():
        with open(f"data/{key}_raw.csv", "rb") as f:
            st.download_button(f"Download {name} raw data", f.read(), f"{key}_raw.csv", "text/csv")

elif menu == "Dashboard":
    st.markdown('<div class="bar">WIDGETS</div>', unsafe_allow_html=True)
    name = st.selectbox("Source", SOURCES)
    df = load(SOURCES[name])
    if df.empty:
        st.info("No cleaned data yet for this source.")
        st.stop()
    brands = st.multiselect("Brands", sorted(df["brand"].dropna().unique()))
    if brands:
        df = df[df["brand"].isin(brands)]
    years = df[df["year"] >= 2000].groupby("year").agg(
        price=("price", "median"), listings=("brand", "size"), mileage=("mileage", "median"))
    gearbox = "transmission" if "transmission" in df else "gearbox_type"
    extra = "fuel_type" if "fuel_type" in df else "region_sale"

    left, right = st.columns(2)
    with left:
        ui.bars(df["brand"].value_counts().head(10), "Top 10 brands")
    with right:
        ui.trend(years, "Price and listings by year of the car")
    a, b, c, d = st.columns(4)
    with a:
        automatic = df[gearbox].dropna().str.lower().str.startswith("auto")
        ui.gauge(round(100 * automatic.mean()) if len(automatic) else 0, "Automatic gearbox")
    with b:
        ui.spark(years["listings"], f"{len(df):,}", "Total listings")
    with c:
        ui.spark(years["price"], f"{df['price'].median() / 1e6:.1f} M", "Median price (F CFA)")
    with d:
        ui.spark(years["mileage"], f"{df['mileage'].median():,.0f}", "Median mileage (km)")
    left, right = st.columns(2)
    with left:
        ui.bars(df[gearbox].value_counts(), "Gearbox")
    with right:
        counts = df[extra].value_counts().head(10)
        if extra == "fuel_type":
            ui.pie(counts, "Fuel type")     # camembert
        else:
            ui.bars(counts, extra.replace("_", " "))
    with st.expander("See the data"):
        st.dataframe(df.head(500))
        st.caption(f"First 500 rows out of {len(df):,}.")

else:
    st.write("Please give us your feedback using one of these forms.")
    st.link_button("Kobo form", KOBO_URL)
    st.link_button("Google form", GOOGLE_URL)
