"""Nettoyage avec pandas."""
import pandas as pd

def to_number(s):
    s = s.astype(str).str.replace(r"\.0$", "", regex=True).str.replace(r"\D", "", regex=True)
    return pd.to_numeric(s, errors="coerce")

def clean(df):
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")].copy()
    if df.empty:
        return df
    for col in ("year", "price", "mileage"):
        df[col] = to_number(df[col])
    # valeurs aberrantes remplacées par des valeurs manquantes
    df["year"] = df["year"].where(df["year"].between(1950, 2027))
    df["price"] = df["price"].where(df["price"].between(100_000, 500_000_000))
    df["mileage"] = df["mileage"].where(df["mileage"] <= 1_000_000)
    return df.drop_duplicates(subset=[c for c in df.columns if c != "page"]).reset_index(drop=True)
