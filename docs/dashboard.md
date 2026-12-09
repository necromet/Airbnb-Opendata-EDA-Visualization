# Dashboard guide

The Streamlit dashboard opens on **Supply**, where you can compare room-type shares across the five boroughs. Build the database and start Streamlit using the repository instructions. [Run locally](../README.md#run-locally)

![Supply view with the borough and room-type filters, a stacked bar chart, and the Manhattan and Queens highlights](../assets/dashboard.png)

## Try the Queens example

1. Choose **Queens** in the **Borough** filter.
2. Choose **Private room** in the **Room type** filter. The listing count should read **7,712**.
3. Expand **View counts and percentages**. The share is approximately **58.4%**, using all 13,197 Queens listings as the denominator.

Select **All boroughs** and **All room types** to return to the full supply view.

## Dashboard views

| View | What to look for |
| --- | --- |
| Supply | Listing count, distinct hosts, verified-host share, room-type composition, and recorded construction years. The Manhattan and Queens highlights always use the full dataset. |
| Review comparisons | Full-dataset group summaries and statistical tests for instant booking and cancellation policy. |
| Hosts & availability | Mean listing ratings by verification status and mean valid calendar availability by borough. |
| Data & methods | Dataset source, cleaning audit, statistical assumptions, and a field dictionary. |

The borough and room-type controls apply to **Supply**. A room-type filter changes the displayed listing count while keeping the chart’s borough denominator fixed. In a comparison across boroughs, a borough without the selected room type has a zero count and share. [Metric definitions](data/dictionary.md) · [Review methods and results](analysis/ab-testing.md)

## Database recovery

If the app says the listing database is missing or unreadable, run `python prepare_data.py` from the project root and reload the dashboard. [Preparation guide](data/preparation.md) · [Documentation index](README.md)

## Code layout

The Streamlit entry point loads DuckDB and wires up the tabs. The views live in the `dashboard` package, with shared chart settings and styles alongside them. Statistical calculations live in `listing_analysis.py`. [Entry point](../data_dashboard_and_abtest.py) · [Supply view](../dashboard/supply.py) · [Review view](../dashboard/reviews.py) · [Hosts, availability, and methods](../dashboard/details.py)
