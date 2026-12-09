# NYC Airbnb Supply Explorer

Explore how short-term rental supply varies across New York City’s five boroughs, and inspect observational comparisons of monthly review activity, host ratings, and calendar availability across **102,058** cleaned listings (**102,057** distinct hosts). In this dataset, **60.5%** of Manhattan listings are entire homes or apartments (`26,331` of `43,558`), while **58.4%** of Queens listings are private rooms (`7,712` of `13,197`).

![NYC Airbnb Supply Explorer opening Supply tab showing room-type shares by borough, with Manhattan and Queens highlighted](assets/dashboard.png)

## Dashboard views

### Supply & borough filtering

Filter listings by **Borough** and **Room type** while keeping each borough’s full listing count as the share denominator, and expand **View counts and percentages** or **Construction year by listing** to inspect exact figures. For example, selecting **Queens** and **Private room** isolates **7,712** listings (**58.44%** of Queens’ `13,197` listings):

![Supply view filtered to Queens and Private room with the counts and percentages table expanded](assets/supply-queens.png)

### Review comparisons

Compares monthly review activity (`reviews_per_month`) across existing listing settings on the full dataset using unadjusted observational tests:

- **Instant booking** (two-sided Welch’s t-test): `+0.007` reviews/month (enabled minus disabled, 95% CI `-0.017` to `+0.030`, `p = 0.583`).
- **Cancellation policy** (one-way ANOVA, Tukey’s HSD gated at `α = 0.05`): `0.026` max gap between means (`F = 1.80`, `p = 0.165`).

![Review comparisons tab showing summary tables and statistical test results for instant booking and cancellation policy](assets/review-comparisons.png)

### Hosts & availability

Shows mean listing ratings on the 5-point scale by host verification status (`3.29` for verified vs. `3.27` for unconfirmed listings) alongside mean valid calendar availability (`0–365` days) by borough, excluding `3,185` out-of-range and `448` missing values:

![Hosts and availability tab showing listing ratings by verification status and average available days by borough](assets/hosts-availability.png)

### Data & methods

Displays the dataset source, the DuckDB `data_quality` audit table (`102,599` source rows → `541` exact duplicates removed → `102,058` unique listings), statistical assumptions, and a collapsible data dictionary:

![Data and methods tab showing the data quality audit table, statistical methods, and data dictionary](assets/data-methods.png)

## Run locally

Use Python 3.13. From the repository root on macOS or Linux, run:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python prepare_data.py
python -m streamlit run data_dashboard_and_abtest.py
```

On Windows PowerShell, create the environment with `py -3.13 -m venv .venv` and activate it with `.\.venv\Scripts\Activate.ps1`.

The preparation command builds `airbnb.db` directly from the bundled `Airbnb_Open_Data.csv` and reports **102,058 unique listings** from **102,599 source rows**. Re-run it whenever the CSV changes. Open [the local dashboard](http://localhost:8501). Select **Queens** and **Private room** to see **7,712 listings** and their **58.4%** share of Queens listings in the dataset.

## Run checks

```bash
python -m unittest discover -s tests
```

## Documentation

Follow the project from the source CSV to the dashboard and review comparisons. [Documentation index](docs/README.md)

- [Project overview](docs/overview.md)
- [Portfolio case study](PORTFOLIO.md) and [exploratory notebook](data_preparation.ipynb)
- [Data preparation](docs/data/preparation.md) and [data dictionary](docs/data/dictionary.md)
- [Exploratory data analysis](docs/analysis/eda.md) and [A/B testing and review comparisons](docs/analysis/ab-testing.md)
- [Dashboard guide](docs/dashboard.md)
- [Change notes](CHANGELOG.md)
