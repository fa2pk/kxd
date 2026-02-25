import json
import random
import time
from datetime import datetime, timezone

from kafka import KafkaProducer

TOPIC = "user_events"


def build_event() -> dict:
    return {
        "event_time": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"),
        "event_type": random.choice(["signup", "login", "purchase", "logout"]),
        "user_id": random.randint(1, 500),
        "source": random.choice(["web", "mobile", "api"]),
    }


def main() -> None:
    producer = KafkaProducer(
        bootstrap_servers="kafka:9092",
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        retries=10,
    )
    while True:
        event = build_event()
        producer.send(TOPIC, event)
        producer.flush()
        print(f"sent: {event}", flush=True)
        time.sleep(1)


if __name__ == "__main__":
    main()
