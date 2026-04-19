import pandas as pd
import random
from datetime import datetime

BASE_PRICES = {
    "RELIANCE": 1350, "TCS": 2524, "HDFCBANK": 810,
    "INFY": 1292, "ICICIBANK": 1321, "HINDUNILVR": 2155,
    "SBIN": 1066, "BHARTIARTL": 1870, "ITC": 304,
    "KOTAKBANK": 374, "LT": 3959, "AXISBANK": 1350,
    "ASIANPAINT": 2360, "MARUTI": 13709, "WIPRO": 204,
    "TITAN": 4505, "NESTLEIND": 1249, "ULTRACEMCO": 11589,
    "BAJFINANCE": 924, "HCLTECH": 1451
}

def simulate_prices():
    records = []
    for symbol, base in BASE_PRICES.items():
        change = random.uniform(-0.015, 0.015)
        price  = round(base * (1 + change), 2)
        records.append({
            "symbol":    symbol,
            "price":     price,
            "open":      round(base, 2),
            "day_high":  round(price * 1.005, 2),
            "day_low":   round(price * 0.995, 2),
            "volume":    random.randint(500000, 5000000),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    return pd.DataFrame(records)

if __name__ == "__main__":
    df = simulate_prices()
    print(df[["symbol", "price", "day_high", "day_low"]].to_string(index=False))
    print(f"\nSimulated {len(df)} stocks at {datetime.now().strftime('%H:%M:%S')}")