# Change notes

## Portfolio showcase update

### Dashboard

- Made the borough and room-type comparison the opening view. Added filters, a chart with an exact-values table, and the Manhattan–Queens finding.
- Consolidated the navigation into supply, review comparisons, hosts and availability, and data and methods. Moved the data dictionary into the methods view.
- Added a screenshot and a guided Queens example to the README.

### Data and reproducibility

- Added a single preparation command that builds a DuckDB database and records cleaning counts. The notebook uses the same cleaning functions.
- Removed 541 exact duplicate rows, yielding 102,058 unique listings. The pipeline rejects conflicting listing IDs and reports missing borough and review values.
- Flagged 3,185 availability values outside 0–365 days. Availability and minimum-night calculations now treat invalid values as missing.
- Calculated verified-host share using distinct host IDs throughout. Pinned runtime dependencies and documented setup from the bundled CSV.

### Statistical comparisons

- Renamed the A/B testing sections to reflect comparisons of existing listing groups. The dashboard reports review activity, cohort sizes, and the limits of the underlying data.
- Added a 95% confidence interval for the Welch estimate. Corrected Tukey pairwise result handling and tied the reported differences to the actual groups.
- Added regression tests for deduplication, invalid values, distinct hosts, borough shares, Welch intervals, and the significant Tukey branch.

### Verification

- Ran six regression tests and built the database from the raw CSV in a clean project copy using the pinned dependencies.
- Checked keyboard access to the borough filter, the Queens private-room count, the empty filter state, and all four tabs in Chromium. Inspected the desktop and 320-pixel layouts.
