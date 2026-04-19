import joblib
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import os
import sys
sys.path.append(os.path.join(os.path.dirname(__file__)))
from features import build_features

def train_model():
    print("=" * 45)
    print("Training Isolation Forest anomaly detector")
    print("=" * 45 + "\n")

    # get features
    df = build_features()

    feature_cols = [
        "price_change_pct",
        "volume_zscore",
        "price_vs_ma20",
        "range_pct",
        "volatility"
    ]

    X = df[feature_cols].values

    # scale features
    print("\nScaling features...")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # train model
    print("Training Isolation Forest...")
    model = IsolationForest(
        n_estimators=100,
        contamination=0.05,
        random_state=42,
        verbose=0
    )
    model.fit(X_scaled)

    # score training data
    scores = model.decision_function(X_scaled)
    predictions = model.predict(X_scaled)

    anomaly_count = (predictions == -1).sum()
    normal_count  = (predictions ==  1).sum()

    print(f"\nTraining complete:")
    print(f"  Total samples : {len(df)}")
    print(f"  Normal        : {normal_count}")
    print(f"  Anomalies     : {anomaly_count}")
    print(f"  Anomaly rate  : {round(anomaly_count/len(df)*100, 2)}%")

    # show top anomalies
    df["anomaly_score"] = scores
    df["is_anomaly"]    = predictions == -1
    top = df[df["is_anomaly"]].sort_values("anomaly_score").head(10)

    print("\nTop 10 anomalies detected in historical data:")
    print(top[["symbol","trade_date","price_change_pct","volume_zscore","anomaly_score"]].to_string(index=False))

    # save model and scaler
    model_dir = os.path.dirname(__file__)
    joblib.dump(model,  os.path.join(model_dir, "model.pkl"))
    joblib.dump(scaler, os.path.join(model_dir, "scaler.pkl"))

    print("\nModel saved to ml_model/model.pkl")
    print("Scaler saved to ml_model/scaler.pkl")

    return model, scaler


if __name__ == "__main__":
    train_model()