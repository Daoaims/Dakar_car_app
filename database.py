"""Base SQLite : une table par source."""
import os, sqlite3
from contextlib import closing
import pandas as pd
from cleaning import clean

DB = "cars.db"
TABLES = ("dakar_auto", "gaaraas")

def read_table(table):
    with closing(sqlite3.connect(DB)) as con:
        exists = con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()
        return pd.read_sql(f"SELECT * FROM {table}", con) if exists else pd.DataFrame()

def save(df, table):
    """Ajoute les nouvelles données sans créer de doublons."""
    if df.empty:
        return
    full = clean(pd.concat([read_table(table), df], ignore_index=True))
    with closing(sqlite3.connect(DB)) as con:
        full.to_sql(table, con, if_exists="replace", index=False)
        con.commit()

def init_db():
    for table in TABLES:
        path = f"data/{table}_clean.csv"
        if read_table(table).empty and os.path.exists(path):
            save(pd.read_csv(path), table)
