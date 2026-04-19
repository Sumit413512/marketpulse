import json
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'ingestion'))

from kafka import KafkaConsumer
from datetime import datetime
from loader import load_to_db, get_connection
import pandas as pd

KAFKA_TOPIC  = "stock-ticks"
KAFKA_SERVER = "localhost:9092"

def create_consumer():
    return KafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_SERVER,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        group_id="stock-consumer-group",
        value_deserializer=lambda v: json.loads(v.decode("utf-8"))
    )

def consume_and_store():
    consumer = create_consumer()
    print(f"Consumer started — listening to topic: {KAFKA_TOPIC}\n")

    batch = []
    batch_size = 20

    for message in consumer:
        try:
            data = message.value
            batch.append(data)
            print(f"  Received: {data['symbol']:15} Rs{data['price']:>10}  {data['sector']}")

            # save to DB every 20 messages (one full batch)
            if len(batch) >= batch_size:
                df = pd.DataFrame(batch)
                df["timestamp"] = pd.to_datetime(df["timestamp"])
                df["is_gaining"] = df["is_gaining"].astype(bool)

                inserted = load_to_db(df)
                print(f"\n  Saved {inserted} rows to PostgreSQL at {datetime.now().strftime('%H:%M:%S')}")
                print("-" * 50)
                batch = []

        except Exception as e:
            print(f"  Error processing message: {e}")
            batch = []

if __name__ == "__main__":
    consume_and_store()