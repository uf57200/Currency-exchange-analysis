import sqlite3
from pathlib import Path
import pandas as pd
from src.config import DB_PATH, ALL_CURRENCIES

CURRENCY_NAMES = {
    "EUR": "Euro", "USD": "US Dollar", "GBP": "British Pound",
    "JPY": "Japanese Yen", "CHF": "Swiss Franc",
    "AUD": "Australian Dollar", "CAD": "Canadian Dollar",
}

def get_connection(db_path=DB_PATH):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def initialize_database(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS currencies (
            code TEXT PRIMARY KEY,
            name TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS rates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            base TEXT NOT NULL,
            quote TEXT NOT NULL,
            rate REAL NOT NULL CHECK(rate > 0),
            UNIQUE(date, base, quote),
            FOREIGN KEY(base) REFERENCES currencies(code),
            FOREIGN KEY(quote) REFERENCES currencies(code)
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_rates_date ON rates(date)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_rates_quote ON rates(quote)")
    conn.executemany(
        "INSERT OR IGNORE INTO currencies(code, name) VALUES (?, ?)",
        [(code, CURRENCY_NAMES[code]) for code in ALL_CURRENCIES]
    )
    conn.commit()

def load_rates(df, db_path=DB_PATH):
    conn = get_connection(db_path)
    try:
        initialize_database(conn)
        records = [
            (row.date.strftime("%Y-%m-%d"), row.base, row.quote, float(row.rate))
            for row in df.itertuples(index=False)
        ]
        conn.executemany("""
            INSERT INTO rates(date, base, quote, rate)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(date, base, quote) DO UPDATE SET rate=excluded.rate
        """, records)
        conn.commit()
        count = conn.execute("SELECT COUNT(*) FROM rates").fetchone()[0]
        print(f"Loaded/upserted {len(records):,} observations. Database now has {count:,} rows.")
    finally:
        conn.close()

def export_rates_to_csv(db_path=DB_PATH, csv_path="data/currency_rates.csv"):
    """Export all stored observations to a reproducible CSV file."""
    csv_file = Path(csv_path)
    csv_file.parent.mkdir(parents=True, exist_ok=True)

    conn = get_connection(db_path)
    try:
        df = pd.read_sql_query(
            "SELECT date, base, quote, rate FROM rates ORDER BY date, quote",
            conn
        )
    finally:
        conn.close()

    if df.empty:
        raise ValueError("Cannot export CSV: the rates database contains no observations.")

    df.to_csv(csv_file, index=False)
    print(f"Exported {len(df):,} observations to {csv_file}.")
    return csv_file
