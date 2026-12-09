---
title: "NYC Airbnb Supply Explorer"
---

# NYC Airbnb Supply Explorer

# NYC Airbnb Supply Explorer — Portfolio Case Study & Live BI

An end-to-end DuckDB data pipeline, statistical analysis core, and interactive Streamlit dashboard comparing short-term rental inventory across New York City’s five boroughs and evaluating listing settings against review activity.

> [!TIP]
> **Stage datasets first for live SQL & Python: **Drag `datasets/airbnb_listings.parquet` (102,058 cleaned listings) and `datasets/airbnb_quality_audit.csv` onto your MemoLab page and click **Import for analysis**, then click **Run All** to activate all KPIs, filters, BI charts, and Pyodide statistical tests.

### Headline Supply Divergence

Across **102,058** cleaned listings (**102,057** distinct hosts), **60.5%** of Manhattan listings are entire homes or apartments (`26,331 / 43,558`), whereas **58.4%** of Queens listings are private rooms (`7,712 / 13,197`). Observational tests on `reviews_per_month` show null differences for instant booking (`p = 0.583`) and cancellation policy (`p = 0.165`).

### Reproducible ETL Contract

A single `clean_listings()` function powers both the exploratory notebook and an atomic `TemporaryDirectory` DuckDB build, isolating corrupt CSVs and preserving a `data_quality` audit row.

### Verified Stack & Snapshot

Python 3.13, DuckDB 2.0, pandas 3.1, SciPy 1.18, statsmodels 0.15, Plotly 7.2, and Streamlit 1.67 — verified by **7/7 passing** `unittest` checks on `102,599` source rows.

> [!NOTE]
> MemoLab SQL Cell (`dataset_overview`)

```sql
SELECT
    COUNT(*) AS unique_listings,
    COUNT(DISTINCT host_id) AS distinct_hosts,
    ROUND(
        COUNT(DISTINCT CASE WHEN host_identity_verified = 'verified' THEN host_id END) * 1.0
        / NULLIF(COUNT(DISTINCT host_id), 0),
        4
    ) AS verified_host_share,
    ROUND(AVG(reviews_per_month), 3) AS mean_reviews_per_month,
    ROUND(AVG(availability_365), 1) AS mean_availability_days
FROM "airbnb_listings"
```

> [!NOTE]
> MemoLab KPI Card (Unique Cleaned Listings) from `dataset_overview`

> [!NOTE]
> MemoLab KPI Card (Verified Hosts Share) from `dataset_overview`

> [!NOTE]
> MemoLab KPI Card (Mean Reviews / Month) from `dataset_overview`

### Supply & Interactive BI

## Interactive Borough & Room-Type Supply Explorer

Filter by borough or room type below to slice the reactive BI grid. Following `dashboard/supply.py`, `borough_share` always uses **all listings in that borough** as its denominator so filtering to *Private room* keeps Queens at **58.4%** rather than an inflated 100%.

> [!NOTE]
> MemoLab SQL Cell (`borough_room_datamart`)

```sql
SELECT
    neighbourhood_group AS borough,
    room_type,
    COUNT(*) AS listings,
    COUNT(CASE WHEN host_identity_verified = 'verified' THEN 1 END) AS verified_listings,
    SUM(COALESCE(number_of_reviews, 0)) AS total_reviews,
    SUM(COUNT(*)) OVER (PARTITION BY neighbourhood_group) AS borough_total,
    ROUND(COUNT(*) * 1.0 / NULLIF(SUM(COUNT(*)) OVER (PARTITION BY neighbourhood_group), 0), 4) AS borough_share,
    ROUND(AVG(price), 2) AS avg_price,
    ROUND(AVG(availability_365), 1) AS avg_availability_days,
    ROUND(AVG(reviews_per_month), 3) AS avg_reviews_per_month
FROM "airbnb_listings"
WHERE neighbourhood_group IS NOT NULL
GROUP BY neighbourhood_group, room_type
ORDER BY borough_total DESC, listings DESC
```

> [!NOTE]
> MemoLab SQL Cell (`borough_summary`)

```sql
SELECT
    neighbourhood_group AS borough,
    COUNT(*) AS listings,
    COUNT(DISTINCT host_id) AS distinct_hosts,
    ROUND(
        COUNT(DISTINCT CASE WHEN host_identity_verified = 'verified' THEN host_id END) * 1.0
        / NULLIF(COUNT(DISTINCT host_id), 0),
        4
    ) AS verified_host_share,
    ROUND(AVG(price), 2) AS avg_price,
    ROUND(QUANTILE_CONT(price, 0.5), 2) AS median_price,
    ROUND(AVG(availability_365), 1) AS avg_availability_days,
    ROUND(AVG(reviews_per_month), 3) AS avg_reviews_per_month,
    ROUND(AVG(review_rate_number), 2) AS avg_rating
FROM "airbnb_listings"
WHERE neighbourhood_group IS NOT NULL
GROUP BY ALL
ORDER BY avg_availability_days ASC
```

> [!NOTE]
> MemoLab SQL Cell (`construction_year_mix`)

```sql
SELECT
    CAST(construction_year AS INTEGER) AS construction_year,
    neighbourhood_group AS borough,
    room_type,
    COUNT(*) AS listings,
    ROUND(AVG(price), 2) AS avg_price
FROM "airbnb_listings"
WHERE construction_year IS NOT NULL AND neighbourhood_group IS NOT NULL
GROUP BY ALL
ORDER BY construction_year ASC, listings DESC
```

> [!NOTE]
> MemoLab Page Filter (`dropdown`): **Borough** on `borough_room_datamart.borough`

> [!NOTE]
> MemoLab Page Filter (`dropdown`): **Room Type** on `borough_room_datamart.room_type`

> [!NOTE]
> MemoLab KPI Card (Listings (Known Boroughs)) from `borough_room_datamart`

> [!NOTE]
> MemoLab KPI Card (Verified-Host Listings) from `borough_room_datamart`

> [!NOTE]
> MemoLab KPI Card (Total Recorded Reviews) from `borough_room_datamart`

> [!NOTE]
> MemoLab Chart (stacked-bar): Room-Type Share by Borough (Full Borough Denominator) from `borough_room_datamart`

> [!NOTE]
> MemoLab Chart (grouped-bar): Listing Volume by Borough & Room Type from `borough_room_datamart`

> [!NOTE]
> MemoLab Chart (horizontal-bar): Mean Valid Calendar Availability by Borough (0–365 Days) from `borough_summary`

> [!NOTE]
> MemoLab Chart (area): Listings by Recorded Construction Year (2003–2022) from `construction_year_mix`

> [!NOTE]
> MemoLab SQL Cell (`borough_room_datamart`)

<details>
<summary>**Engineering Note: Preventing Denominator Distortion & Zero-Count Gaps**</summary>

In `dashboard/supply.py`, borough shares are calculated before filtering by room type and missing combinations (such as hotel rooms in the Bronx and Staten Island) are explicitly reindexed to `0` via `reindex(..., fill_value=0)`. In this MemoLab datamart, the DuckDB window function `SUM(listings) OVER (PARTITION BY borough)` preserves the exact same invariant.

</details>

### Statistical Comparisons

## Observational Listing-Setting Comparisons

> [!WARNING]
> **Observational scope (no causal claims): **The bundled dataset lacks booking counts and randomized assignments. Both tests measure unadjusted associations on `reviews_per_month` (right-skewed: overall mean `1.375`, median `0.740`, missing for `15,818` of `102,058` listings).

> [!NOTE]
> MemoLab SQL Cell (`setting_review_cohorts`)

```sql
SELECT
    'Instant booking' AS comparison_group,
    CASE WHEN instant_bookable THEN 'Enabled' ELSE 'Disabled' END AS setting_value,
    COUNT(*) AS eligible_listings,
    ROUND(AVG(reviews_per_month), 3) AS mean_reviews_per_month,
    ROUND(QUANTILE_CONT(reviews_per_month, 0.5), 3) AS median_reviews_per_month,
    ROUND(STDDEV_SAMP(reviews_per_month), 3) AS stddev_reviews_per_month
FROM "airbnb_listings"
WHERE reviews_per_month IS NOT NULL AND instant_bookable IS NOT NULL
GROUP BY instant_bookable
UNION ALL
SELECT
    'Cancellation policy' AS comparison_group,
    cancellation_policy AS setting_value,
    COUNT(*) AS eligible_listings,
    ROUND(AVG(reviews_per_month), 3) AS mean_reviews_per_month,
    ROUND(QUANTILE_CONT(reviews_per_month, 0.5), 3) AS median_reviews_per_month,
    ROUND(STDDEV_SAMP(reviews_per_month), 3) AS stddev_reviews_per_month
FROM "airbnb_listings"
WHERE reviews_per_month IS NOT NULL AND cancellation_policy IS NOT NULL
GROUP BY cancellation_policy
ORDER BY comparison_group ASC, eligible_listings DESC
```

### Instant Booking (Welch’s t-Test)

**Observed difference: **`+0.007` reviews/month (enabled `1.379` vs. disabled `1.372`).

**95% CI & p-value: **`-0.017 to +0.030`, `p = 0.583` (`15,915` excluded). Because the interval spans zero, there is no statistical evidence of a mean difference.

### Cancellation Policy (One-Way ANOVA)

**Largest gap between means: **`0.026` reviews/month (flexible `1.386`, moderate `1.382`, strict `1.360`).

**Omnibus test & gate: **`F = 1.80`, `p = 0.165` (`15,888` excluded). Pairwise Tukey HSD tests are gated at `α = 0.05` and suppressed.

> [!NOTE]
> MemoLab Chart (grouped-bar): Mean vs. Median Reviews/Month by Listing Setting from `setting_review_cohorts`

> [!NOTE]
> MemoLab SQL Cell (`setting_review_cohorts`)

> [!NOTE]
> MemoLab Python Cell (Pyodide): **Reproduce Welch's t-Test & One-Way ANOVA in Pyodide WASM**

```python
import pandas as pd
from scipy import stats

reviews = await note.asql("""
    SELECT reviews_per_month, instant_bookable, cancellation_policy
    FROM "airbnb_listings"
    WHERE reviews_per_month IS NOT NULL
""")
for col in ("reviews_per_month", "instant_bookable", "cancellation_policy"):
    if reviews[col].dtype == "object":
        reviews[col] = [None if type(v).__name__ == "JsNull" else v for v in reviews[col]]
reviews["reviews_per_month"] = pd.to_numeric(reviews["reviews_per_month"], errors="coerce")
reviews = reviews.dropna(subset=["reviews_per_month"])

# 1. Instant booking: two-sided Welch's t-test (mirrors listing_analysis.py)
instant = reviews.dropna(subset=["instant_bookable"])
enabled = instant.loc[instant["instant_bookable"] == True, "reviews_per_month"]
disabled = instant.loc[instant["instant_bookable"] == False, "reviews_per_month"]
welch = stats.ttest_ind(enabled, disabled, equal_var=False)
ci = welch.confidence_interval()

# 2. Cancellation policy: one-way ANOVA, Tukey HSD gated at alpha = 0.05
policies = reviews.dropna(subset=["cancellation_policy"])
policy_means = policies.groupby("cancellation_policy")["reviews_per_month"].mean()
samples = [g["reviews_per_month"].to_numpy() for _, g in policies.groupby("cancellation_policy")]
anova = stats.f_oneway(*samples)

pd.DataFrame([
    {
        "Comparison": "Instant booking (Welch t-test)",
        "Eligible_Listings": len(instant),
        "Observed_Effect": f"{enabled.mean() - disabled.mean():+.4f} reviews/mo",
        "Test_Statistic": f"t = {welch.statistic:.3f}",
        "P_Value": round(float(welch.pvalue), 4),
        "Gate_Decision": f"95% CI [{ci.low:+.3f}, {ci.high:+.3f}] spans 0",
    },
    {
        "Comparison": "Cancellation policy (One-way ANOVA)",
        "Eligible_Listings": len(policies),
        "Observed_Effect": f"{policy_means.max() - policy_means.min():.4f} max gap",
        "Test_Statistic": f"F = {anova.statistic:.3f}",
        "P_Value": round(float(anova.pvalue), 4),
        "Gate_Decision": "p >= 0.05; Tukey HSD suppressed",
    },
])
```

### Architecture & Data Pipeline

## End-to-End Architecture & Data Quality Contract

### Single-Source Cleaning Flow

1. `Airbnb_Open_Data.csv` (102,599 rows) is loaded by `clean_listings()` in `prepare_data.py`.
2. Exact duplicates are dropped (541 rows), primary-key uniqueness on `id` is asserted, and borough typos (`manhatan`, `brookln`) are normalized.
3. The pipeline writes `airbnb_data` + `data_quality` into `airbnb.db`, shared by both `data_preparation.ipynb` and `data_dashboard_and_abtest.py`.

### Atomic Write & Cache Safety

- **Atomic database swap: **Builds inside `TemporaryDirectory` and replaces the live file via `Path.replace()` so bad CSVs cannot corrupt `airbnb.db`.
- **Cache invalidation: **Streamlit’s `@st.cache_data` keys on `st_mtime_ns` and validates `data_version == 1`.
- **Distinct-host denominator: **`verified_host_share()` deduplicates `host_id` before dividing, preventing multi-listing hosts from inflating verification rates.

| Codebase Layer & Module Inventory |  |  |
| --- | --- | --- |
| Layer | Key Files | Responsibility |
| **Data preparation** | `prepare_data.py` | Deduplication, ID validation, typo & currency cleaning, range masking, atomic DuckDB build |
| **Statistical core** | `listing_analysis.py` | Borough room-mix shares, distinct verified-host share, Welch’s t-test, one-way ANOVA + gated Tukey HSD |
| **Dashboard entry** | `data_dashboard_and_abtest.py` | Read-only DuckDB loader with mtime cache invalidation and four-tab Streamlit layout |
| **Dashboard views** | `dashboard/supply.py, reviews.py, details.py, charts.py, styles.css` | Interactive borough/room filters, review cohort tables, host ratings & availability charts, methods |
| **Exploratory notebook** | `data_preparation.ipynb` | DuckDB SQL room-mix query, quality audit inspection, and numeric field summaries |
| **Test suite** | `tests/test_prepare_data.py, test_analysis.py, test_dashboard.py` | 7 regression and Streamlit AppTest checks covering edge cases and statistical directions |

> [!NOTE]
> MemoLab SQL Cell (`quality_audit_view`)

```sql
SELECT
    check_order,
    check_name,
    record_count,
    handling
FROM "airbnb_quality_audit"
ORDER BY check_order ASC
```

> [!NOTE]
> MemoLab SQL Cell (`quality_audit_view`)

<details>
<summary>**Cleaning Rules & 26-Column Schema Summary**</summary>

- **Column normalization: **Lowercase snake_case; drops source `license` column; parses `price` ($50–$1,200) and `service_fee` ($10–$240) to numeric.
- **Range masking: **Masks `availability_365` outside `0–365` (3,185 rows) to `NULL` while preserving `availability_invalid = TRUE`; masks `minimum_nights < 1` (13 rows) to `NULL`.
- **Host & rating context: **Mean 5-point rating is `3.29` (verified, `n = 50,687`) vs. `3.27` (unconfirmed, `n = 50,777`).

</details>

### Verification & Reproducibility

## Automated Checks & Local Reproduction

- [x] **Data preparation tests (3 checks): **Exact deduplication, invalid availability/minimum-night masking, atomic rollback on conflicting IDs, and full-borough share denominators.
- [x] **Statistical analysis tests (3 checks): **Distinct-host verification share, Welch CI sign/direction, and Tukey HSD significant vs. non-significant branches.
- [x] **Dashboard AppTest (1 check): **Zero-count borough handling under room-type filtering and empty-selection state.
- [x] **Database build verification: **102,058 unique listings prepared from 102,599 source rows (541 duplicates removed, 3,185 invalid availability values flagged).

<details>
<summary>**Local Setup & CLI Commands (Python 3.13)**</summary>

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python prepare_data.py
python -m unittest discover -s tests -v
python -m streamlit run data_dashboard_and_abtest.py
```

</details>

<details>
<summary>**Known Limitations & Analytical Caveats**</summary>

- **Unspecified collection date: **Findings apply strictly to the bundled [Kaggle Airbnb Open Data](https://www.kaggle.com/datasets/arianazmoudeh/airbnbopendata) snapshot.
- **Unadjusted observational groups: **Welch’s t-test and one-way ANOVA do not control for borough, room type, price, or host tenure.
- **Right-skewed & partially missing reviews: **`reviews_per_month` has mean `1.375` vs. median `0.740` and is missing for `15.5%` of listings.
- **Ambiguous calendar availability: **`availability_365` conflates guest bookings with host calendar blocks and is reported descriptively.

</details>
