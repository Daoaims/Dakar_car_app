import streamlit as st
import ui
from scraper import scrape
from cleaning import clean
from database import init_db, read_table, save

# >>> A REMPLACER par les liens de vos deux formulaires <<<
KOBO_URL = "https://ee.kobotoolbox.org/x/W0divRRN"
GOOGLE_URL = "https://forms.gle/jx1SD8ZhWaTTKcXMA"

SOURCES = {"Dakar-Auto": "dakar_auto", "Gaaraas": "gaaraas"}

st.set_page_config(page_title="Senegal Car Data", page_icon="🚗", layout="wide")
init_db()
st.markdown(ui.CSS, unsafe_allow_html=True)
PAGES = ["Home", "Scrape data", "Download raw data", "Dashboard", "Evaluate the app"]

def go_to(page):
    st.session_state.menu = page

st.session_state.setdefault("menu", "Home")
st.session_state.menu = st.session_state.menu or "Home"
logo, nav = st.columns([1, 3])
logo.markdown("### 🚗 Car**Data**")
nav.segmented_control("Menu", PAGES, key="menu", label_visibility="collapsed")
menu = st.session_state.menu or "Home"

if menu == "Home":
    st.markdown(ui.HERO, unsafe_allow_html=True)
    st.write("")
    for col, page, icon in zip(st.columns(4), PAGES[1:], ["🔎", "⬇️", "📊", "📝"]):
        col.button(f"{icon} {page}", on_click=go_to, args=(page,), type="primary", width="stretch")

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
    df = read_table(SOURCES[name])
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
        ui.bars(df[extra].value_counts().head(10), extra.replace("_", " "))
    with st.expander("See the data"):
        st.dataframe(df)

else:
    st.write("Please give us your feedback using one of these forms.")
    st.link_button("Kobo form", KOBO_URL)
    st.link_button("Google form", GOOGLE_URL)
