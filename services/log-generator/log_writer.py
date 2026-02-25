import json
import random
import time
from datetime import datetime, timezone
from pathlib import Path

log_path = Path("/var/log/app/app.log")
log_path.parent.mkdir(parents=True, exist_ok=True)

while True:
    rec = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "level": random.choice(["INFO", "WARN", "ERROR"]),
        "service": "app-gateway",
        "message": random.choice([
            "request served",
            "order created",
            "upstream timeout",
            "cache miss",
        ]),
    }
    with log_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")
    time.sleep(2)
