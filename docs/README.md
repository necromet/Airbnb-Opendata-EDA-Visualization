# Project documentation

NYC Airbnb Supply Explorer turns a bundled listings CSV into a DuckDB dataset, an exploratory analysis, and a Streamlit dashboard. Start with the [project overview](overview.md) or go straight to the [local setup](../README.md#run-locally).

## Data

- [Data preparation](data/preparation.md) covers the source, cleaning rules, audit counts, and DuckDB output.
- [Data dictionary](data/dictionary.md) defines the fields and denominators used in the analysis.

## Analysis

- [Exploratory data analysis](analysis/eda.md) describes the borough and room-type mix, review distribution, and availability coverage.
- [A/B testing and review comparisons](analysis/ab-testing.md) documents the observational tests for instant booking and cancellation policy.

## Application

- [Dashboard guide](dashboard.md) walks through the filters, charts, and four dashboard views.
- [Change notes](../CHANGELOG.md) track the portfolio update and its verification.
