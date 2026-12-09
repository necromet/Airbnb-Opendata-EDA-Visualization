# Verification Log (DO NOT PASTE OR UPLOAD TO MEMOLAB)

- **Title**: NYC Airbnb Supply Explorer
- **Mode**: hybrid
- **Generated At**: 2026-12-09T02:25:15.747Z
- **Reviewed Revision / State**: git commit 5208587da04276c5b1a1598950352e8ad767166c (local showcase updates in working tree)

## Verification Notes & Evidence

- HEAD commit inspected: 5208587da04276c5b1a1598950352e8ad767166c with local showcase edits (README.md, PORTFOLIO.md, prepare_data.py, listing_analysis.py, data_dashboard_and_abtest.py, dashboard/, docs/, tests/).
- Automated test suite executed: `.venv/bin/python -m unittest discover -s tests -v` -> Ran 7 tests in 0.744s, OK.
- Database inspection verified: airbnb_data has 102,058 rows, 26 columns; data_quality has 102,599 source_rows, 541 duplicate_rows, 102,058 unique_listings, 29 missing_borough, 15,818 missing_reviews_per_month, 3,185 invalid_availability, 448 missing_availability, 13 invalid_minimum_nights.
- Statistical outputs verified directly against airbnb_listings.parquet: Welch t-test diff=+0.0065, 95% CI [-0.017, +0.030], p=0.5830 (n=86,143); One-way ANOVA max gap=0.0257, F=1.800, p=0.1653 (n=86,170).
