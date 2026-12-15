"""HTTP API container for Used Textbook Marketplace.

Run: python3 src/api.py
"""
import json
import re
from http.server import BaseHTTPRequestHandler, HTTPServer

import db as database
from marketplace import MarketplaceError, MarketplaceService


class MarketplaceHandler(BaseHTTPRequestHandler):
    """Routes HTTP requests to MarketplaceService and serializes JSON responses."""

    service: MarketplaceService = None

    def do_GET(self):
        if self.path == "/listings":
            return self._send_json(200, self.service.list_available())
        match = re.fullmatch(r"/listings/(\d+)", self.path)
        if match:
            return self._dispatch(200, self.service.get_listing, int(match.group(1)))
        self._send_json(404, {"error": "Endpoint not found."})

    def do_POST(self):
        body = self._parse_json_body()
        if body is None:
            return self._send_json(400, {"error": "Request body must be valid JSON."})
        if match := re.fullmatch(r"/listings/(\d+)/buy", self.path):
            if "buyerId" not in body or "paymentDetails" not in body:
                return self._send_json(400, {"error": "Fields 'buyerId' and 'paymentDetails' are required."})
            return self._dispatch(201, self.service.buy_textbook, int(match.group(1)), body["buyerId"], body["paymentDetails"])
        if match := re.fullmatch(r"/listings/(\d+)/confirmHandover", self.path):
            if "buyerId" not in body:
                return self._send_json(400, {"error": "Field 'buyerId' is required."})
            return self._dispatch(200, self.service.confirm_handover, int(match.group(1)), body["buyerId"])
        if match := re.fullmatch(r"/listings/(\d+)/cancel", self.path):
            if "actorId" not in body:
                return self._send_json(400, {"error": "Field 'actorId' is required."})
            return self._dispatch(200, self.service.cancel_listing, int(match.group(1)), body["actorId"])
        self._send_json(404, {"error": "Endpoint not found."})

    def _dispatch(self, ok_status, fn, *args):
        try:
            self._send_json(ok_status, fn(*args))
        except MarketplaceError as err:
            self._send_json(err.http_status, {"error": str(err)})

    def _parse_json_body(self):
        raw_len = int(self.headers.get("Content-Length", "0") or 0)
        if raw_len == 0:
            return {}
        try:
            data = json.loads(self.rfile.read(raw_len).decode("utf-8"))
            return data if isinstance(data, dict) else None
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None

    def _send_json(self, status_code, payload):
        encoded = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format, *args):
        return


def create_server(conn, host="127.0.0.1", port=8000):
    """Create an HTTPServer bound to the given SQLite connection."""
    MarketplaceHandler.service = MarketplaceService(conn)
    return HTTPServer((host, port), MarketplaceHandler)


if __name__ == "__main__":
    conn = database.connect("marketplace.db", demo_data=True)
    server = create_server(conn, port=8000)
    print("Used Textbook Marketplace API running at http://127.0.0.1:8000/listings (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        conn.close()
