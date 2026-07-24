from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from .evaluate import load_data, evaluate
from .matcher import score_pair, predict_all, find_calendar_duplicates


def handler_factory(data_dir: str):
    crm, calendar, _ = load_data(data_dir)
    crm_by_id = {r["crm_id"]: r for r in crm}; cal_by_id = {r["event_id"]: r for r in calendar}
    class Handler(BaseHTTPRequestHandler):
        def respond(self, status, payload):
            body = json.dumps(payload, indent=2).encode(); self.send_response(status); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            parts = [p for p in urlparse(self.path).path.split("/") if p]
            if parts == ["health"]: return self.respond(200, {"status": "ok"})
            if parts == ["matches"]: return self.respond(200, {"matches": [p.to_dict() for p in predict_all(crm, calendar)]})
            if parts == ["duplicates", "calendar"]: return self.respond(200, {"duplicates": find_calendar_duplicates(calendar)})
            if len(parts) == 3 and parts[0] == "match":
                if parts[1] not in crm_by_id or parts[2] not in cal_by_id: return self.respond(404, {"error": "unknown record id"})
                return self.respond(200, score_pair(crm_by_id[parts[1]], cal_by_id[parts[2]]).to_dict())
            if parts == ["evaluation"]: return self.respond(200, evaluate(data_dir))
            return self.respond(404, {"error": "routes: /health, /matches, /match/{crm_id}/{calendar_id}, /duplicates/calendar, /evaluation"})
        def log_message(self, format, *args): pass
    return Handler

if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("--data-dir", default="data"); parser.add_argument("--port", type=int, default=8000); args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler_factory(args.data_dir)); print(f"Serving http://127.0.0.1:{args.port}"); server.serve_forever()
