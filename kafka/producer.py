import json
import time
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ingestion'))

from kafka import KafkaProducer
from datetime import datetime
from fetch_stocks import fetch_live_prices
from simulator import simulate_prices
from cleaner import clean_stock_data

KAFKA_TOPIC = "stock-ticks"
KAFKA_SERVER = "localhost:9092"

def create_producer():
    return KafkaProducer(
        bootstrap_servers=KAFKA_SERVER,
        value_serializer=lambda v: json.dumps(v).encode("utf-8")
    )

def publish_prices(use_simulator=True):
    producer = create_producer()
    print(f"Producer started — publishing to topic: {KAFKA_TOPIC}\n")

    while True:
        try:
            # get data
            if use_simulator:
                raw_df = simulate_prices()
            else:
                raw_df = fetch_live_prices()

            clean_df = clean_stock_data(raw_df)

            # publish each stock as a separate message
            for _, row in clean_df.iterrows():
                message = {
                    "symbol":     row["symbol"],
                    "price":      float(row["price"]),
                    "open":       float(row["open"]),
                    "day_high":   float(row["day_high"]),
                    "day_low":    float(row["day_low"]),
                    "volume":     int(row["volume"]),
                    "change_pct": float(row["change_pct"]),
                    "day_range":  float(row["day_range"]),
                    "is_gaining": bool(row["is_gaining"]),
                    "sector":     row["sector"],
                    "timestamp":  row["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
                }
                producer.send(KAFKA_TOPIC, value=message)
                print(f"  Published: {row['symbol']:15} Rs{row['price']:>10}")

            producer.flush()
            print(f"\nPublished {len(clean_df)} messages at {datetime.now().strftime('%H:%M:%S')}")
            print("-" * 50)
            time.sleep(10)

        except KeyboardInterrupt:
            print("\nProducer stopped.")
            producer.close()
            break
        except Exception as e:
            print(f"Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    # use_simulator=True  means offline/fake data
    # use_simulator=False means live NSE data
    publish_prices(use_simulator=True)