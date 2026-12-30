"""Private Compose fixture. Only the smoke driver reads the captured deliveries."""

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

EVENTS = Path("/tmp/hooks.jsonl")


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode()
        event = {"path": self.path, "auth": self.headers.get("Authorization", ""), "body": body}
        with EVENTS.open("a") as out:
            out.write(json.dumps(event) + "\n")
        self.send_response(204)
        self.end_headers()


if __name__ == "__main__":
    EVENTS.write_text("")
    with HTTPServer(("webhook", 8081), Receiver) as server:
        server.serve_forever()
