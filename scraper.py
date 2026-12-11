"""Scraping avec Selenium uniquement (même logique que le notebook)."""
import os, sys
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service

URLS = {"dakar_auto": "https://dakar-auto.com/senegal/voitures-4?&page={}",
        "gaaraas": "https://www.gaaraas.com/fr/users/dakar-auto?page={}"}

def get_driver():
    options = webdriver.ChromeOptions()
    for arg in ("--headless=new", "--no-sandbox", "--disable-dev-shm-usage"):
        options.add_argument(arg)
    if os.path.exists("/usr/bin/chromedriver"):      # Streamlit Cloud
        options.binary_location = "/usr/bin/chromium"
        return webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=options)
    return webdriver.Chrome(options=options)          # ordinateur personnel

def text(c, css):
    found = c.find_elements(By.CSS_SELECTOR, css)
    return found[0].text if found else None

def parse_dakar(c):
    words = text(c, ".listing-card__header__title").split()
    attrs = [a.text for a in c.find_elements(By.CSS_SELECTOR, ".listing-card__attribute")]
    attrs += [None] * (4 - len(attrs))
    category = (text(c, ".listing-card__header__category") or "").split()
    return {"brand": words[0], "model": " ".join(words[1:-1]) or None, "year": words[-1],
            "condition": text(c, ".badge-primary"),
            "price": text(c, ".listing-card__header__price"),
            "mileage": attrs[1], "transmission": attrs[2], "fuel_type": attrs[3],
            "owner": (text(c, ".time-author") or "")[4:],
            "image_url": c.find_element(By.CSS_SELECTOR, "img").get_attribute("src"),
            "category": " ".join(category[:-1])}

def parse_gaaraas(c):
    words = text(c, "h4").split()
    year = words.pop(0) if words[0].isdigit() else None
    values = c.find_elements(By.CSS_SELECTOR, ".value")
    return {"brand": words[0], "model": " ".join(words[1:]) or None, "year": year,
            "price": text(c, ".price"),
            "mileage": values[1].text if len(values) > 1 else None,
            "gearbox_type": text(c, ".transmission"), "region_sale": text(c, ".location")}

def scrape(source, first_page, last_page, progress=None):
    card, parse = ((".listing-card", parse_dakar) if source == "dakar_auto"
                   else (".ad-specification", parse_gaaraas))
    driver, data = get_driver(), []
    try:
        driver.implicitly_wait(3)
        total = last_page - first_page + 1
        for n, page in enumerate(range(first_page, last_page + 1), 1):
            driver.get(URLS[source].format(page))
            for container in driver.find_elements(By.CSS_SELECTOR, card):
                try:
                    data.append(parse(container))
                except Exception:
                    pass          # annonce incomplète : on passe à la suivante
            if progress:
                progress(n / total)
    finally:
        driver.quit()
    return pd.DataFrame(data)

if __name__ == "__main__":        # ex : python scraper.py gaaraas 100
    from cleaning import clean
    source, pages = sys.argv[1], int(sys.argv[2])
    clean(scrape(source, 1, pages)).to_csv(f"data/{source}_clean.csv", index=False)
