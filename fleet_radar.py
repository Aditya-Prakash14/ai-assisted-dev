# fleet_radar.py
# Fleet Radar + Breakdown Oracle: one browser page on top of the real KM-Waechter code.
# Run:  python fleet_radar.py   then open http://127.0.0.1:8000
# Needs pandas (analyze.py uses it). Nothing else beyond the standard library.

import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from analyze import analyze, separation
from fleet_report import fleet_summary
from km_wachter import SERVICE_INTERVAL_KM, WARN_AT_PERCENT, needs_service, wear_percent

HERE = Path(__file__).parent


def build_payload() -> dict:
    """Run the real rules and the risk analysis on fleet_history.csv and return one JSON-ready dict."""
    scored, report, weights = analyze(HERE / "fleet_history.csv")
    cars, rule_cars = [], []
    for row in scored.itertuples():
        # fleet_history.csv stores km since service; the rules want the odometer at last service.
        car = {"id": row.car_id, "odometer": int(row.odometer_km),
               "last_service_km": int(row.odometer_km - row.km_since_service)}
        cars.append({
            "id": row.car_id,
            "odometer_km": int(row.odometer_km),
            "km_since_service": int(row.km_since_service),
            "avg_daily_km": int(row.avg_daily_km),
            "load_factor": float(row.load_factor),
            "age_years": int(row.age_years),
            "wear": wear_percent(car["odometer"] - car["last_service_km"], SERVICE_INTERVAL_KM),
            "due": needs_service(car),
            "risk": float(row.risk),
            "broke_down": int(row.broke_down),
        })
        rule_cars.append(car)
    summary = fleet_summary(rule_cars)

    broke = scored["broke_down"] == 1
    flagged_broke = sum(1 for c in cars if c["broke_down"] and c["due"])
    columns = [{"column": name, "broken_mean": float(r.broken_mean), "healthy_mean": float(r.healthy_mean),
                "separation": float(r.separation), "separates": bool(r.separates)}
               for name, r in report.iterrows()]
    return {
        "rule": {"interval_km": SERVICE_INTERVAL_KM, "warn_at_percent": WARN_AT_PERCENT},
        "summary": summary,
        "cars": cars,
        "columns": columns,
        "weights": {k: float(v) for k, v in weights.items()},
        "score_separation": float(separation(scored["risk"], broke)),
        "broke_total": int(broke.sum()),
        "broke_flagged_by_rule": flagged_broke,
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/api/fleet":
            body, kind = json.dumps(build_payload()).encode(), "application/json"
        elif self.path in ("/", "/index.html"):
            body, kind = (HERE / "fleet_radar.html").read_bytes(), "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args) -> None:
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Fleet Radar running: open http://127.0.0.1:{port}  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()
