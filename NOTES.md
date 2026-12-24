# Notes

## What was broken and fixed
- `km_wachter.py`: `wear_percent` used floor division (`//`) instead of true division (`/`), so any car under 15,000 km reported 0% wear. Changing it to `/` makes 14,900 / 15,000 report 99.3%.
- `fleet_report.py` and `needs_service`: missing `last_service_km` values no longer crash the report or default to 0. Those cars stay in `count`, are skipped in average wear, and are not flagged as due.
- `fleet_utils.py`: `MILES_PER_KM` was set to `1.609` (kilometres per mile instead of miles per kilometre), overstating UK partner distances by ~2.6x. Changed to `0.621371` so `km_to_miles(100)` returns `62.1`.

## What I left untouched
- Kept `SERVICE_INTERVAL_KM = 15000`, `WARN_AT_PERCENT = 80`, `settings.cfg`, and `verify.py` completely unchanged.

## What I checked and approved
- Required the agent to report helper-module findings before editing them, and approved only the `MILES_PER_KM` fix.
- Approved the missing-reading design choice (leave out of average, do not flag).
- Checked the added tests: the missing-reading test in `test_fleet_report.py` and the 12,000 km vs 11,999 km boundary tests in `test_km_wachter.py`.

## What the breakdown data showed
- Across 120 cars in `fleet_history.csv` (26 broke down), `odometer_km` (53,448 vs 53,302) and `age_years` (5.88 vs 5.89) showed no real difference between broken and healthy cars.
- The real signals are `km_since_service` (11,678 vs 7,261), `avg_daily_km` (160 vs 131), and `load_factor` (0.60 vs 0.51).
- `analyze.py` builds a percentile-based 0–100 risk score weighted 47% / 29% / 25% so the correlated "driven hard" signals aren't double-counted. Note that the 0.84 separation is measured in-sample on the same 120 cars.
