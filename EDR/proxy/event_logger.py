import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config/proxy_config.json") as file:
    CONFIG = json.load(file)

LOG_FILE = ROOT / CONFIG["logging"]["log_file"]


def log_network_event(client_ip, method, decision, reason):

    if not CONFIG["logging"]["enabled"]:
        return

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": "local_policy_test",
        "source_ip": client_ip,
        "method": method,
        "decision": decision,
        "reason": reason
    }

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(event) + "\n")

    return event
