import joblib
import pandas as pd
import numpy as np
import psycopg2
import os
import time
from datetime import datetime
from features import build_features

DB_CONFIG = {
    "host":     "localhost",
    "database": "marketpulse",
    "user":     "postgres",
    "password": "admin@123",
    "port":     5432
}

FEATURE_COLS = [
    "price_change_pct",
    "volume_zscore",
    "price_vs_ma20",
    "range_pct",
    "volatility"
]

def get_conn():
    return psycopg2.connect(**DB_CONFIG)

def create_alerts_table():
    conn   = get_conn()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id            SERIAL PRIMARY KEY,
            symbol        VARCHAR(20),
            trade_date    DATE,
            severity      VARCHAR(10),
            anomaly_score NUMERIC(10,6),
            price_change  NUMERIC(6,2),
            volume_zscore NUMERIC(10,4),
            detected_at   TIMESTAMP DEFAULT NOW()
        );
    """)
    conn.commit()
    cursor.close()
    conn.close()
    print("Alerts table ready")

def get_severity(score):
    if score < -0.15:
        return "HIGH"
    elif score < -0.10:
        return "MEDIUM"
    else:
        return "LOW"

def run_inference():
    model_dir = os.path.dirname(__file__)
    model     = joblib.load(os.path.join(model_dir, "model.pkl"))
    scaler    = joblib.load(os.path.join(model_dir, "scaler.pkl"))

    print("Loading features...")
    df = build_features()

    if df.empty:
        print("No features available")
        return

    # get latest data only — last 5 days
    # get latest data only — last 5 days
    latest_date = pd.to_datetime(df["trade_date"].max())
    recent = df[df["trade_date"].apply(pd.Timestamp) >= (
        latest_date - pd.Timedelta(days=5)
    )].copy()

    if recent.empty:
        print("No recent data")
        return

    X        = recent[FEATURE_COLS].values
    X_scaled = scaler.transform(X)
    scores   = model.decision_function(X_scaled)
    preds    = model.predict(X_scaled)

    recent["anomaly_score"] = scores
    recent["is_anomaly"]    = preds == -1

    anomalies = recent[recent["is_anomaly"]].copy()

    if anomalies.empty:
        print(f"  {datetime.now().strftime('%H:%M:%S')} — No anomalies detected")
        return

    # save to alerts table
    conn   = get_conn()
    cursor = conn.cursor()

    for _, row in anomalies.iterrows():
        severity = get_severity(row["anomaly_score"])
        cursor.execute("""
            INSERT INTO alerts
                (symbol, trade_date, severity, anomaly_score, price_change, volume_zscore)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT DO NOTHING;
        """, (
            row["symbol"],
            row["trade_date"],
            severity,
            round(float(row["anomaly_score"]), 6),
            round(float(row["price_change_pct"]), 2),
            round(float(row["volume_zscore"]), 4)
        ))

        print(f"  ALERT [{severity:6}] {row['symbol']:12} "
              f"chg: {row['price_change_pct']:+.2f}%  "
              f"vol_z: {row['volume_zscore']:+.2f}  "
              f"score: {row['anomaly_score']:.4f}")

    conn.commit()
    cursor.close()
    conn.close()
    print(f"  Saved {len(anomalies)} alerts at {datetime.now().strftime('%H:%M:%S')}")


if __name__ == "__main__":
    print("=" * 45)
    print("MarketPulse — Anomaly detection running")
    print("=" * 45 + "\n")

    create_alerts_table()

    print("\nRunning inference every 60 seconds...")
    print("Press Ctrl+C to stop\n")

    while True:
        try:
            run_inference()
            time.sleep(60)
        except KeyboardInterrupt:
            print("\nStopped.")
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(10)