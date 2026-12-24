# Fleet Radar + Breakdown Oracle

One browser page that shows a fleet's service status at a glance, and points at the cars that are likely to
break down *before* the 80% service rule would flag them.

It runs on the real KM-Waechter code in this repo: `wear_percent` and `needs_service` (`km_wachter.py`),
`fleet_summary` (`fleet_report.py`) and the risk model in `analyze.py`. The 15,000 km interval and the 80%
warning limit are unchanged.

## Who it is for
- **Fleet managers** at leasing, rental and car-subscription companies, who today work from spreadsheets
  and a nightly text report.
- **Workshops and service partners** who need to know which cars to expect and in what order.
- **Insurers and telematics vendors** who want a transparent, explainable breakdown-risk signal.

## What it is worth to them
- **One screen instead of a nightly printout.** Every car, colour-coded by wear, with a what-if slider
  (80% down to 60%) to see how many more cars a stricter limit would pull in, without changing the official rule.
- **The 80% rule, graded against reality.** A small table shows the rule flagged 32 cars and 17 of them
  (53%) later broke down, against 10% of the 88 it did not flag. It missed 9 of the 26 breakdowns.
- **It shows what does not matter.** In the 120-car history, total mileage and age made no difference
  (averages of 53,448 vs 53,302 km and 5.88 vs 5.89 years for broken vs healthy cars). Distance since the
  last service (11,678 vs 7,261 km) and hard driving (daily km, load) did. Teams stop servicing by "old and
  high-mileage" and start servicing by what predicts failures.
- **A watchlist beyond the rule.** Among cars the 80% rule has not flagged, the Oracle's top 10 had 3
  breakdowns (30%) vs 8% for the other unflagged cars. That is a short list worth a phone call or an
  early inspection.
- **Explainable, not a black box.** A 0-100 score from three columns with visible weights
  (47% / 29% / 25%), no machine-learning model to defend in a customer meeting.

## Honest limits
- The score is built and judged on the same 120 cars (separation 0.84), so real results will be weaker.
- 26 breakdowns is a small sample; the watchlist hit rate is a lead to investigate, not a guarantee.
- At the same list size the 80% rule alone catches about as many breakdowns (17 of 26) as the score does,
  so the Oracle complements the rule; it does not replace it.
- Cars with no last-service reading are not flagged and are left out of the average (a design choice).

## Run it
```
python fleet_radar.py          # needs pandas, which analyze.py already uses
```
Then open http://127.0.0.1:8000 in a browser. Use `python fleet_radar.py 8080` for another port.

## Next upgrade
Upload your own fleet CSV in the page, and check the score on cars it has never seen (a train/test split)
so the "what is it worth" claim is measured on out-of-sample data.
