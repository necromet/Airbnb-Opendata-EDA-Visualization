# NYC Airbnb Supply Explorer — Portfolio Case Study

An end-to-end data pipeline, exploratory analysis, and interactive Streamlit application examining how short-term rental supply varies across New York City’s five boroughs—and testing whether listing settings show measurable differences in monthly review activity.

> **Headline finding:** Across **102,058** cleaned listings (**102,057** distinct hosts), **60.5%** of Manhattan listings are entire homes or apartments (`26,331` of `43,558`), while **58.4%** of Queens listings are private rooms (`7,712` of `13,197`). Observational comparisons across instant booking and cancellation policies show **no statistically clear difference** in monthly review activity (`p = 0.583` and `p = 0.165`).

![NYC Airbnb Supply Explorer dashboard showing borough and room-type filters, KPI summary cards, a 100% stacked horizontal bar chart of room-type shares by borough, and Manhattan and Queens highlights](assets/dashboard.png)

*Figure 1: Opening **Supply** view in the Streamlit application ([data_dashboard_and_abtest.py](data_dashboard_and_abtest.py), [dashboard/supply.py](dashboard/supply.py)).*

---

## 1. Problem & Scope

Short-term rental markets behave differently across city neighborhoods: comparing raw listing counts hides structural differences in what kind of inventory hosts actually offer. This project helps analysts and product stakeholders answer two concrete questions using a reproducible local workflow:

1. **Supply composition:** How does the mix of entire homes/apartments, private rooms, shared rooms, and hotel rooms differ across NYC’s five boroughs?
2. **Listing settings vs. review activity:** Do listings with instant booking enabled—or with flexible, moderate, or strict cancellation policies—show different monthly review rates?

- **Dataset:** Bundled `Airbnb_Open_Data.csv` corresponding to Arian Azmoudeh’s [Airbnb Open Data](https://www.kaggle.com/datasets/arianazmoudeh/airbnbopendata) (`102,599` source rows; one row per listing after deduplication).
- **Scope note:** The original scrape date is unspecified, and the source contains neither booking counts nor randomized treatment assignments. All findings describe the bundled dataset, and setting comparisons are framed strictly as observational group comparisons.
- **Stack:** Python 3.13, pandas, DuckDB, SciPy, statsmodels, Plotly, Streamlit, and `unittest` (pinned in [requirements.txt](requirements.txt)).

---

## 2. Architecture & Workflow

A single preparation script cleans the CSV and builds a local DuckDB database (`airbnb.db`) with both the cleaned listings table and a one-row quality audit. Both the exploratory notebook and the Streamlit app read from the same cleaning contract so figures never drift between exploration and presentation.

```mermaid
flowchart LR
    CSV["Airbnb_Open_Data.csv (102,599 rows)"] --> Prep["prepare_data.py (clean & validate)"]
    Prep --> DB["airbnb.db (airbnb_data + data_quality)"]
    Prep --> NB["data_preparation.ipynb (DuckDB SQL & summaries)"]
    DB --> App["data_dashboard_and_abtest.py (Streamlit)"]
    Analysis["listing_analysis.py (mix, hosts, Welch, ANOVA)"] --> App
    Tests["tests/ (7 regression & AppTest checks)"] -. verifies .-> Prep
    Tests -. verifies .-> Analysis
    Tests -. verifies .-> App
```

| Layer | Responsibility | Key files |
| --- | --- | --- |
| **Data preparation** | Deduplication, ID validation, typo normalization, currency parsing, range masking, atomic DuckDB write | [prepare_data.py](prepare_data.py) |
| **Statistical core** | Room-mix shares, distinct verified-host share, Welch’s t-test, one-way ANOVA + gated Tukey HSD | [listing_analysis.py](listing_analysis.py) |
| **Exploratory notebook** | Reproducible SQL & pandas summaries reusing `clean_listings()` | [data_preparation.ipynb](data_preparation.ipynb) |
| **Interactive dashboard** | Four tabs: *Supply*, *Review comparisons*, *Hosts & availability*, and *Data & methods* | [data_dashboard_and_abtest.py](data_dashboard_and_abtest.py), [dashboard/](dashboard) |
| **Verification** | Automated regression tests for ETL, statistics, and Streamlit filter edge cases | [tests/](tests) |

---

## 3. Data Preparation & Quality Audit

Rather than silently dropping malformed records or allowing out-of-range values to skew averages, [prepare_data.py](prepare_data.py) validates primary-key integrity, preserves an explicit `availability_invalid` flag, and persists an audit table (`data_quality`) alongside `airbnb_data`.

### Cleaning rules
1. Remove exact duplicate rows and reject empty datasets, missing IDs, or conflicting duplicate listing IDs.
2. Standardize column names, normalize two borough spelling variants (`manhatan` → `Manhattan`, `brookln` → `Brooklyn`), and drop the source `license` column.
3. Parse `price` and `service_fee` strings into numeric values and coerce `instant_bookable` to a nullable Boolean.
4. Mask `availability_365` values outside `0–365` days to missing (while retaining `availability_invalid = True`) and mask `minimum_nights < 1` to missing.

### Audit of the bundled CSV

| Quality check | Count | Handling |
| --- | ---: | --- |
| Source rows | 102,599 | Loaded from `Airbnb_Open_Data.csv` |
| Exact duplicate rows removed | 541 | Dropped prior to primary-key check |
| **Unique listings** | **102,058** | Stored in `airbnb_data` with `PRIMARY KEY (id)` |
| Missing borough (`neighbourhood_group`) | 29 | Retained in totals; excluded from borough-level shares |
| Missing `reviews_per_month` | 15,818 | Excluded from review-activity comparisons (~15.5%) |
| Out-of-range availability (`< 0` or `> 365`) | 3,185 | Flagged in `availability_invalid` and set to `NULL` |
| Availability missing in source | 448 | Preserved as `NULL` |
| Minimum stay `< 1` night | 13 | Set to `NULL` |

*Field-level counts are measured after deduplication; a single listing can contribute to more than one check.*

---

## 4. Key Findings

### 4.1 Borough Supply Mix

Manhattan and Brooklyn together represent **83.5%** (`85,189` of `102,058`) of cleaned listings, but the borough room-type profiles diverge sharply:

| Borough | Listings | Entire home/apt | Private room | Shared room | Hotel room |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Manhattan** | 43,558 | **60.5%** (26,331) | 37.3% (16,232) | 2.1% (895) | 0.2% (100) |
| **Brooklyn** | 41,631 | 49.2% (20,475) | 48.8% (20,325) | 2.0% (824) | <0.1% (7) |
| **Queens** | 13,197 | 38.8% (5,118) | **58.4%** (7,712) | 2.7% (359) | 0.1% (8) |
| **Bronx** | 2,694 | 37.9% (1,020) | **57.9%** (1,559) | 4.3% (115) | 0.0% (0) |
| **Staten Island** | 949 | 49.9% (474) | 48.5% (460) | 1.6% (15) | 0.0% (0) |

*Denominators include all listings in each borough. An additional 29 listings lack a recorded borough and appear in the dataset total (`102,058`).*

Reproducible DuckDB query (used in [data_preparation.ipynb](data_preparation.ipynb) and [docs/analysis/eda.md](docs/analysis/eda.md)):

```sql
SELECT
    neighbourhood_group AS borough,
    room_type,
    COUNT(*) AS listings,
    COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY neighbourhood_group) AS borough_share
FROM airbnb_data
WHERE neighbourhood_group IS NOT NULL
GROUP BY neighbourhood_group, room_type
ORDER BY borough, listings DESC;
```

### 4.2 Observational Review Comparisons (Null Results)

Both analyses evaluate `reviews_per_month` (overall `n = 86,240`, mean `1.375`, median `0.740`) on listings with both the outcome and grouping field recorded ([listing_analysis.py](listing_analysis.py), [dashboard/reviews.py](dashboard/reviews.py)).

#### Instant booking (two-sided Welch’s t-test)

| Instant booking | Eligible listings | Mean reviews/month | Median |
| --- | ---: | ---: | ---: |
| Enabled | 42,901 | 1.379 | 0.75 |
| Disabled | 43,242 | 1.372 | 0.74 |

- **Result:** Enabled minus disabled = **`+0.007` reviews/month**, 95% CI **`−0.017` to `+0.030`**, **`p = 0.583`** (`15,915` listings excluded due to missing fields).
- **Interpretation:** The confidence interval spans zero; there is no clear evidence of a mean difference in review activity between groups.

#### Cancellation policy (one-way ANOVA, Tukey HSD gated at α = 0.05)

| Policy | Eligible listings | Mean reviews/month | Median |
| --- | ---: | ---: | ---: |
| Flexible | 28,636 | 1.386 | 0.75 |
| Moderate | 28,861 | 1.382 | 0.75 |
| Strict | 28,673 | 1.360 | 0.73 |

- **Result:** Largest gap between group means = **`0.026` reviews/month**, **`F = 1.80`**, **`p = 0.165`** (`15,888` listings excluded).
- **Interpretation:** Because the omnibus test does not cross `α = 0.05`, pairwise Tukey HSD comparisons are suppressed to avoid false-positive subgroup claims.

### 4.3 Supporting Host & Calendar Context

- **Host verification:** Across `102,057` distinct hosts, **49.8%** have at least one verified listing. Mean listing ratings on the 5-point scale are nearly identical between verified (`3.29`, `n = 50,687`) and unconfirmed (`3.27`, `n = 50,777`) listings.
- **Calendar availability:** Across `98,425` listings with valid `0–365`-day availability (overall mean `134.5` days, median `90`), mean available days are lower in Brooklyn (`122.7`) and Manhattan (`134.4`) than in Queens (`158.5`), the Bronx (`177.3`), and Staten Island (`196.2`). Because calendar unavailability conflates guest bookings with host blocks, availability is presented descriptively rather than as occupancy.

---

## 5. Engineering Decisions That Matter

| Constraint | Decision | Consequence |
| --- | --- | --- |
| **Notebook vs. dashboard drift** | Shared `clean_listings()` in [prepare_data.py](prepare_data.py) consumed by both the notebook and database build | Audit counts, room shares, and statistical cohorts match across every surface |
| **Partial-write corruption on bad source CSVs** | Build DuckDB in a `TemporaryDirectory` and atomically swap via `Path.replace()`, paired with `DATA_VERSION` + `st_mtime_ns` cache keys | A conflicting listing ID fails safely without overwriting the existing database, and rebuilds invalidate Streamlit’s cache automatically |
| **Misleading 100% shares when filtering** | Compute borough shares before applying the room-type filter and reindex missing borough/room combinations to `0` ([dashboard/supply.py](dashboard/supply.py#L89-L99)) | Filtering to *Private room* still shows Queens at `58.4%` (not `100%`), and boroughs lacking a room type (e.g., hotel rooms in the Bronx) render cleanly as zero |
| **Overcounting multi-listing hosts** | Deduplicate `host_id` inside `verified_host_share()` ([listing_analysis.py](listing_analysis.py#L20-L25)) | Verified-host percentage reflects distinct hosts rather than listing-weighted rows |
| **Overclaiming causality on observational data** | Reframed A/B test views as observational *Review comparisons*, added Welch 95% CIs, and gated Tukey HSD on omnibus ANOVA significance | Prevents treating non-randomized, unadjusted listing slices as causal experiment results |

---

## 6. Verification

Automated checks cover data preparation, statistical edge cases, and Streamlit filter behavior (`7` tests in [tests/](tests), all passing):

- [tests/test_prepare_data.py](tests/test_prepare_data.py): exact deduplication, invalid availability/minimum-night masking, atomic rollback on conflicting listing IDs, and full-borough share denominators.
- [tests/test_analysis.py](tests/test_analysis.py): distinct-host verification share, Welch confidence-interval sign/direction, and Tukey HSD significant vs. non-significant branches.
- [tests/test_dashboard.py](tests/test_dashboard.py): Streamlit `AppTest` verification of zero-count boroughs under room-type filtering and the empty-selection state.

Additional manual verification documented in [CHANGELOG.md](CHANGELOG.md) includes clean-environment database rebuilds and Chromium checks across desktop and 320px viewports.

---

## 7. Limitations

- **Unspecified collection date:** Findings apply to the bundled CSV snapshot and cannot be attributed to a specific calendar year or regulatory regime.
- **Unadjusted observational comparisons:** Welch’s t-test and one-way ANOVA do not adjust for borough, room type, price, or host tenure, and assume independent listing observations.
- **Right-skewed & partially missing review metric:** `reviews_per_month` is right-skewed (mean `1.375` vs. median `0.740`) and missing for `15.5%` of listings.
- **Ambiguous calendar availability:** `availability_365` does not distinguish booked nights from host-blocked nights.

---

## 8. Reproduce Locally

Requires Python 3.13. From the repository root:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python prepare_data.py
python -m unittest discover -s tests
python -m streamlit run data_dashboard_and_abtest.py
```

**Expected verification checks:**
1. `python prepare_data.py` reports **102,058 unique listings** from **102,599 rows** (`541` duplicates removed, `3,185` invalid availability values flagged).
2. `python -m unittest discover -s tests` passes all **7 tests**.
3. In the local dashboard (`http://localhost:8501`), filtering **Borough → Queens** and **Room type → Private room** displays **7,712 listings** and a **58.4%** borough share.

---

## Supporting Documentation

- [README.md](README.md) — Quickstart and project entry point
- [docs/data/preparation.md](docs/data/preparation.md) & [docs/data/dictionary.md](docs/data/dictionary.md) — Cleaning rules, schema, and metric denominators
- [docs/analysis/eda.md](docs/analysis/eda.md) & [docs/analysis/ab-testing.md](docs/analysis/ab-testing.md) — Exploratory tables and statistical methodology
- [docs/dashboard.md](docs/dashboard.md) & [CHANGELOG.md](CHANGELOG.md) — Dashboard guide and showcase revision notes
