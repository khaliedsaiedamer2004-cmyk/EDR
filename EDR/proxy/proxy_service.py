

import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

from policy_engine import evaluate_request
from event_logger import log_network_event

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config/proxy_config.json") as file:
    CONFIG = json.load(file)

HOST = CONFIG["proxy"]["listen_host"]
PORT = CONFIG["proxy"]["listen_port"]


class LabRequestHandler(BaseHTTPRequestHandler):

    def handle_test_request(self):

        client_ip = self.client_address[0]
        method = self.command
        user_agent = self.headers.get("User-Agent", "")

        # Fixed simulated destination; no external forwarding.
        destination_port = 80

        if self.path != "/lab-test":
            decision, reason = "DENY", "Unknown test endpoint"
        else:
            decision, reason = evaluate_request(
                client_ip,
                destination_port,
                method,
                user_agent
            )

        log_network_event(client_ip, method, decision, reason)

        status_code = 200 if decision == "ALLOW" else 403

        response = {
            "environment": "isolated_lab",
            "client_ip": client_ip,
            "method": method,
            "decision": decision,
            "reason": reason
        }

        body = json.dumps(response).encode("utf-8")

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()

        if method != "HEAD":
            self.wfile.write(body)

        print(f"[{decision}] {client_ip} | {method} | {reason}")

    do_GET = handle_test_request
    do_HEAD = handle_test_request
    do_POST = handle_test_request


if __name__ == "__main__":

    server = HTTPServer((HOST, PORT), LabRequestHandler)

    print("[STARTED] Project25 Local Policy Service")
    print(f"[LISTENING] http://{HOST}:{PORT}")
    print("[MODE] Isolated lab - no external forwarding")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[STOPPED] Service terminated")
    finally:
        server.server_close()
