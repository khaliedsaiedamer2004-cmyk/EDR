import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config/egress_policy.json") as file:
    POLICY = json.load(file)


def evaluate_request(client_ip, port, method, user_agent):

    if client_ip not in POLICY["allowed_clients"]:
        return "DENY", "Unauthorized client"

    if port not in POLICY["allowed_destination_ports"]:
        return "DENY", "Destination port not allowed"

    if method not in POLICY["allowed_methods"]:
        return "DENY", "HTTP method not allowed"

    if POLICY["require_user_agent"] and not user_agent:
        return "DENY", "Missing User-Agent"

    return "ALLOW", "Local test policy matched"
