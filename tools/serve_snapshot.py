"""Small local fixture/bridge server. Does NOT collect data from Telekom."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import ipaddress

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, required=True)
    parser.add_argument("--bind", default="127.0.0.1", help="Literal local IP only")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    address = ipaddress.ip_address(args.bind)
    if address.version != 4 or address.is_unspecified or not (address.is_loopback or address.is_private):
        parser.error("--bind must be a specific private IPv4 or loopback address")
    if not args.file.is_file():
        parser.error("JSON file not found")

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path != "/account.json":
                self.send_error(404)
                return
            try:
                raw = args.file.read_bytes()
                if len(raw) > 2_000_000:
                    raise ValueError("too large")
                data = json.loads(raw)
                if not isinstance(data, dict) or data.get("schema_version") != 1:
                    raise ValueError("invalid schema")
            except (OSError, ValueError):
                self.send_error(503, "Snapshot not available")
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, fmt, *values):
            # Don't write request paths or account data into access logs.
            pass

    if not address.is_loopback:
        print("WARNING: Unauthenticated HTTP on a LAN interface. Use sample data only.")
    print(f"Serving snapshot at http://{address}:{args.port}/account.json")
    with ThreadingHTTPServer((str(address), args.port), Handler) as server:
        server.serve_forever()

if __name__ == "__main__":
    main()
