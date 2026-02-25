from datetime import datetime, timezone
from random import choice, randint

from fastapi import FastAPI

app = FastAPI(title="Mock API")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/events/latest")
def latest_event() -> dict:
    return {
        "event_id": randint(1000, 9999),
        "event_type": choice(["view", "click", "checkout"]),
        "user_id": randint(1, 500),
        "event_time": datetime.now(timezone.utc).isoformat(),
    }
