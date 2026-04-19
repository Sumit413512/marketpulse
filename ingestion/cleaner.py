import pandas as pd
from datetime import datetime

def clean_stock_data(df: pd.DataFrame) -> pd.DataFrame:
    
    # remove rows where price is 0 or missing
    df = df[df["price"] > 0].copy()
    df = df.dropna(subset=["symbol", "price"])

    # fix data types
    df["price"]     = pd.to_numeric(df["price"],    errors="coerce").round(2)
    df["open"]      = pd.to_numeric(df["open"],     errors="coerce").round(2)
    df["day_high"]  = pd.to_numeric(df["day_high"], errors="coerce").round(2)
    df["day_low"]   = pd.to_numeric(df["day_low"],  errors="coerce").round(2)
    df["volume"]    = pd.to_numeric(df["volume"],   errors="coerce").fillna(0).astype(int)
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # add derived columns
    df["change_pct"] = ((df["price"] - df["open"]) / df["open"] * 100).round(2)
    df["day_range"]  = (df["day_high"] - df["day_low"]).round(2)
    df["is_gaining"] = df["change_pct"] > 0

    # add sector mapping
    sector_map = {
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
    df["sector"] = df["symbol"].map(sector_map).fillna("Other")

    # clean up
    df = df.dropna(subset=["price"])
    df = df.reset_index(drop=True)

    return df


if __name__ == "__main__":
    # test with simulator data
    from simulator import simulate_prices

    raw_df = simulate_prices()
    print("RAW DATA:")
    print(raw_df[["symbol", "price", "volume"]].to_string(index=False))

    clean_df = clean_stock_data(raw_df)
    print("\nCLEANED DATA:")
    print(clean_df[["symbol", "price", "change_pct", "sector", "is_gaining"]].to_string(index=False))
    print(f"\nRows in: {len(raw_df)}  |  Rows out: {len(clean_df)}")