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

def get_connection():
    return psycopg2.connect(**DB_CONFIG)

def load_to_db(df: pd.DataFrame) -> int:
    if df.empty:
        print("  No data to load")
        return 0

    conn   = get_connection()
    cursor = conn.cursor()

    insert_query = """
        INSERT INTO raw_ticks (
            symbol, price, open, day_high, day_low,
            volume, change_pct, day_range, is_gaining,
            sector, timestamp
        ) VALUES (
            %s, %s, %s, %s, %s,
            %s, %s, %s, %s,
            %s, %s
        )
    """

    rows_inserted = 0
    for _, row in df.iterrows():
        try:
            cursor.execute(insert_query, (
                row["symbol"],
                row["price"],
                row["open"],
                row["day_high"],
                row["day_low"],
                int(row["volume"]),
                row["change_pct"],
                row["day_range"],
                bool(row["is_gaining"]),
                row["sector"],
                row["timestamp"]
            ))
            rows_inserted += 1
        except Exception as e:
            print(f"  Error inserting {row['symbol']}: {e}")

    conn.commit()
    cursor.close()
    conn.close()

    return rows_inserted


if __name__ == "__main__":
    from simulator import simulate_prices
    from cleaner import clean_stock_data

    print("Testing loader...\n")

    raw_df   = simulate_prices()
    clean_df = clean_stock_data(raw_df)

    inserted = load_to_db(clean_df)
    print(f"Inserted {inserted} rows into raw_ticks")
    print("\nVerifying — reading back from database:")

    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT symbol, price, sector, timestamp 
        FROM raw_ticks 
        ORDER BY id DESC 
        LIMIT 5;
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    for row in rows:
        print(f"  {row[0]:15} Rs{row[1]:>10}  {row[2]:15}  {row[3]}")