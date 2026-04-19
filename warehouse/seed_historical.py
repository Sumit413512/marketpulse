import yfinance as yf
import psycopg2
import pandas as pd
from datetime import datetime

DB_CONFIG = {
    "host":     "localhost",
    "database": "marketpulse",
    "user":     "postgres",
    "password": "admin@123",
    "port":     5432
}

SYMBOLS = [
    "RELIANCE", "TCS", "HDFCBANK", "INFY", "ICICIBANK",
    "HINDUNILVR", "SBIN", "BHARTIARTL", "ITC", "KOTAKBANK",
    "LT", "AXISBANK", "ASIANPAINT", "MARUTI", "WIPRO",
    "TITAN", "NESTLEIND", "ULTRACEMCO", "BAJFINANCE", "HCLTECH"
]

SECTOR_MAP = {
    "RELIANCE":   "Energy",      "TCS":        "IT",
    "HDFCBANK":   "Banking",     "INFY":       "IT",
    "ICICIBANK":  "Banking",     "HINDUNILVR": "FMCG",
    "SBIN":       "Banking",     "BHARTIARTL": "Telecom",
    "ITC":        "FMCG",        "KOTAKBANK":  "Banking",
    "LT":         "Engineering", "AXISBANK":   "Banking",
    "ASIANPAINT": "Paint",       "MARUTI":     "Auto",
    "WIPRO":      "IT",          "TITAN":      "Consumer",
    "NESTLEIND":  "FMCG",        "ULTRACEMCO": "Cement",
    "BAJFINANCE": "Finance",     "HCLTECH":    "IT"
}


def get_conn():
    return psycopg2.connect(**DB_CONFIG)


def seed_dim_stocks():
    print("Seeding dim_stock...")
    conn   = get_conn()
    cursor = conn.cursor()
    for symbol in SYMBOLS:
        cursor.execute("""
            INSERT INTO dim_stock (symbol, sector, exchange)
            VALUES (%s, %s, 'NSE')
            ON CONFLICT (symbol) DO NOTHING;
        """, (symbol, SECTOR_MAP.get(symbol, "Other")))
    conn.commit()
    cursor.close()
    conn.close()
    print(f"  Done — {len(SYMBOLS)} stocks")


def seed_dim_dates():
    print("Seeding dim_date...")
    conn   = get_conn()
    cursor = conn.cursor()
    dates  = pd.date_range(start="2020-01-01", end="2026-12-31", freq="D")
    for d in dates:
        cursor.execute("""
            INSERT INTO dim_date (full_date, day, month, year, quarter, day_name, is_weekend)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (full_date) DO NOTHING;
        """, (d.date(), d.day, d.month, d.year, d.quarter, d.strftime("%A"), d.weekday() >= 5))
    conn.commit()
    cursor.close()
    conn.close()
    print(f"  Done — {len(dates)} dates")


def seed_ohlcv():
    print("\nDownloading historical data...")
    conn   = get_conn()
    cursor = conn.cursor()
    total  = 0

    for symbol in SYMBOLS:
        try:
            # download and flatten
            df = yf.download(
                f"{symbol}.NS",
                start="2020-01-01",
                end=datetime.today().strftime("%Y-%m-%d"),
                progress=False,
                auto_adjust=True
            )

            if df.empty:
                print(f"  SKIP {symbol}")
                continue

            # flatten multi-level columns
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)

            df = df.reset_index()
            count = 0

            for _, row in df.iterrows():
                try:
                    o = round(float(row["Open"]),   2)
                    h = round(float(row["High"]),   2)
                    l = round(float(row["Low"]),    2)
                    c = round(float(row["Close"]),  2)
                    v = int(float(row["Volume"]))
                    d = row["Date"]
                    if hasattr(d, "date"):
                        d = d.date()
                    chg = round((c - o) / o * 100, 2) if o > 0 else 0.0

                    cursor.execute("""
                        INSERT INTO mart_daily_ohlcv
                            (symbol, trade_date, open, high, low, close, volume, change_pct)
                        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
                        ON CONFLICT (symbol, trade_date) DO NOTHING;
                    """, (symbol, d, o, h, l, c, v, chg))
                    count += 1

                except Exception:
                    continue

            conn.commit()
            total += count
            print(f"  OK  {symbol:15} — {count} rows")

        except Exception as e:
            print(f"  ERR {symbol}: {e}")

    cursor.close()
    conn.close()
    print(f"\nTotal inserted: {total} rows")


if __name__ == "__main__":
    print("=" * 45)
    print("MarketPulse — warehouse seed")
    print("=" * 45 + "\n")
    seed_dim_stocks()
    seed_dim_dates()
    seed_ohlcv()
    print("\nDone!")