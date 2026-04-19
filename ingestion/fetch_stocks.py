import yfinance as yf
import pandas as pd
from datetime import datetime
import time

NIFTY_50 = [
    "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "ICICIBANK.NS",
    "HINDUNILVR.NS", "SBIN.NS", "BHARTIARTL.NS", "ITC.NS", "KOTAKBANK.NS",
    "LT.NS", "AXISBANK.NS", "ASIANPAINT.NS", "MARUTI.NS", "WIPRO.NS",
    "TITAN.NS", "NESTLEIND.NS", "ULTRACEMCO.NS", "BAJFINANCE.NS", "HCLTECH.NS"
]

def fetch_live_prices():
    records = []
    for symbol in NIFTY_50:
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.fast_info
            records.append({
                "symbol":    symbol.replace(".NS", ""),
                "price":     round(data.last_price or 0, 2),
                "open":      round(data.open or 0, 2),
                "day_high":  round(data.day_high or 0, 2),
                "day_low":   round(data.day_low or 0, 2),
                "volume":    int(data.three_month_average_volume or 0),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })
            print(f"  OK  {symbol.replace('.NS','')}")
        except Exception as e:
            print(f"  ERR {symbol}: {e}")

    return pd.DataFrame(records)

if __name__ == "__main__":
    print("Starting live price fetch...\n")
    while True:
        df = fetch_live_prices()
        if not df.empty:
            print("\n" + df[["symbol", "price", "day_high", "day_low"]].to_string(index=False))
            print(f"\nFetched {len(df)} stocks at {datetime.now().strftime('%H:%M:%S')}")
        else:
            print("No data returned — check internet connection")
        print("-" * 50)
        time.sleep(10)