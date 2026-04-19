import psycopg2
import pandas as pd

DB_CONFIG = {
    "host":     "localhost",
    "database": "marketpulse",
    "user":     "postgres",
    "password": "admin@123",
    "port":     5432
}

def get_conn():
    return psycopg2.connect(**DB_CONFIG)

def build_features():
    print("Building feature table...")
    conn = get_conn()

    query = """
        SELECT
            symbol,
            trade_date,
            open,
            high,
            low,
            close,
            volume,
            change_pct
        FROM mart_daily_ohlcv
        WHERE open > 0
          AND close > 0
          AND volume > 0
        ORDER BY symbol, trade_date
    """

    df = pd.read_sql(query, conn)
    conn.close()

    print(f"  Loaded {len(df)} rows from warehouse")

    # feature 1: price change %
    df["price_change_pct"] = df["change_pct"]

    # feature 2: volume z-score per symbol
    df["volume_mean"] = df.groupby("symbol")["volume"].transform("mean")
    df["volume_std"]  = df.groupby("symbol")["volume"].transform("std")
    df["volume_zscore"] = (
        (df["volume"] - df["volume_mean"]) / df["volume_std"]
    ).round(4)

    # feature 3: price vs 20-day moving average
    df["ma20"] = (
        df.groupby("symbol")["close"]
        .transform(lambda x: x.rolling(20, min_periods=1).mean())
    ).round(2)
    df["price_vs_ma20"] = ((df["close"] - df["ma20"]) / df["ma20"] * 100).round(4)

    # feature 4: day range as % of price
    df["range_pct"] = ((df["high"] - df["low"]) / df["close"] * 100).round(4)

    # feature 5: volatility — rolling 10-day std of change_pct
    df["volatility"] = (
        df.groupby("symbol")["change_pct"]
        .transform(lambda x: x.rolling(10, min_periods=1).std())
    ).round(4)

    # keep only feature columns
    features = df[[
        "symbol",
        "trade_date",
        "price_change_pct",
        "volume_zscore",
        "price_vs_ma20",
        "range_pct",
        "volatility"
    ]].dropna()

    print(f"  Feature table ready — {len(features)} rows, {len(features.columns)} columns")
    print(features.head(5).to_string(index=False))

    return features


if __name__ == "__main__":
    df = build_features()
    print(f"\nSymbols: {df['symbol'].nunique()}")
    print(f"Date range: {df['trade_date'].min()} to {df['trade_date'].max()}")