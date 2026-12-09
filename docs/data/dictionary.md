# Data dictionary

Each row in `airbnb_data` (inside `airbnb.db`) represents one unique, cleaned NYC Airbnb listing (**102,058** rows, **26** columns) derived from `Airbnb_Open_Data.csv` (**102,599** source rows). See [Data preparation](preparation.md) for the cleaning pipeline and audit counts.

## `airbnb_data` table

### Listing and host identity

| Column | Source column | DuckDB type | Nulls | Range / values | Meaning |
| --- | --- | --- | ---: | --- | --- |
| `id` | `id` | `BIGINT` | 0 | `1,001,254` – `57,367,417` | Primary key; unique listing identifier. |
| `name` | `NAME` | `VARCHAR` | 250 | 61,281 distinct | Listing title. |
| `host_id` | `host id` | `BIGINT` | 0 | `123,600,518` – `98,763,129,024` | Host identifier used for distinct host counts (102,057 distinct). |
| `host_identity_verified` | `host_identity_verified` | `VARCHAR` | 289 | `verified`, `unconfirmed` | Host verification status recorded on the listing. |
| `host_name` | `host name` | `VARCHAR` | 404 | 13,190 distinct | Host display name. |
| `calculated_host_listings_count` | `calculated host listings count` | `DOUBLE` | 319 | `1` – `332` | Host listing count supplied by the source, used for the notebook’s numeric summary. |

### Location

| Column | Source column | DuckDB type | Nulls | Range / values | Meaning |
| --- | --- | --- | ---: | --- | --- |
| `neighbourhood_group` | `neighbourhood group` | `VARCHAR` | 29 | `Manhattan`, `Brooklyn`, `Queens`, `Bronx`, `Staten Island` | NYC borough after spelling normalization (`manhatan` → `Manhattan`, `brookln` → `Brooklyn`). |
| `neighbourhood` | `neighbourhood` | `VARCHAR` | 16 | 224 distinct | Neighborhood name within the borough (e.g., `Kensington`, `Midtown`, `Harlem`). |
| `lat` | `lat` | `DOUBLE` | 8 | `40.49979` – `40.91697` | Listing latitude in decimal degrees. |
| `long` | `long` | `DOUBLE` | 8 | `-74.24984` – `-73.70522` | Listing longitude in decimal degrees. |
| `country` | `country` | `VARCHAR` | 532 | `United States` | Country name. |
| `country_code` | `country code` | `VARCHAR` | 131 | `US` | ISO country code. |

### Listing attributes, policy, and pricing

| Column | Source column | DuckDB type | Nulls | Range / values | Meaning |
| --- | --- | --- | ---: | --- | --- |
| `room_type` | `room type` | `VARCHAR` | 0 | `Entire home/apt`, `Private room`, `Shared room`, `Hotel room` | Listing room category. |
| `construction_year` | `Construction year` | `DOUBLE` | 214 | `2003` – `2022` | Reported building construction year. |
| `price` | `price` | `DOUBLE` | 247 | `50` – `1,200` | Nightly price in USD, parsed as numeric after stripping `$`, `,`, and spaces. |
| `service_fee` | `service fee` | `DOUBLE` | 273 | `10` – `240` | Platform service fee in USD, parsed as numeric after stripping `$`, `,`, and spaces. |
| `instant_bookable` | `instant_bookable` | `BOOLEAN` | 105 | `True`, `False` | Whether instant booking is enabled, stored as a nullable Boolean. |
| `cancellation_policy` | `cancellation_policy` | `VARCHAR` | 76 | `flexible`, `moderate`, `strict` | Recorded cancellation policy. |
| `minimum_nights` | `minimum nights` | `DOUBLE` | 413 | `1` – `5,645` | Minimum stay in nights. Values below `1` (13 rows) are masked to missing (`NULL`). |
| `house_rules` | `house_rules` | `VARCHAR` | 51,842 | 1,976 distinct | Free-text house rules provided by the host. |

### Reviews and calendar availability

| Column | Source column | DuckDB type | Nulls | Range / values | Meaning |
| --- | --- | --- | ---: | --- | --- |
| `number_of_reviews` | `number of reviews` | `DOUBLE` | 183 | `0` – `1,024` | Recorded total number of reviews. |
| `last_review` | `last review` | `VARCHAR` | 15,832 | 2,477 distinct | Date string of the most recent review (e.g., `10/19/2021`). |
| `reviews_per_month` | `reviews per month` | `DOUBLE` | 15,818 | `0.01` – `90.0` | Monthly review activity supplied by the source, used as the outcome for review comparisons. |
| `review_rate_number` | `review rate number` | `DOUBLE` | 319 | `1` – `5` | Listing rating on a five-point scale. |
| `availability_365` | `availability 365` | `DOUBLE` | 3,633 | `0` – `365` | Available calendar days within a 365-day horizon. Values outside `0–365` (3,185 rows) are masked to `NULL`; 448 rows were already missing. Unavailable days can reflect bookings or host blocks. |
| `availability_invalid` | — (derived) | `BOOLEAN` | 0 | `True`, `False` | `True` if the source `availability 365` value was non-null and outside `0–365` before cleaning. |

### Dropped source column

| Source column | Action | Reason |
| --- | --- | --- |
| `license` | Dropped | Removed during `clean_listings()` in `prepare_data.py` and excluded from `airbnb_data`. |

## `data_quality` table

A single-row audit table written by `prepare_data.py` alongside `airbnb_data`.

| Column | DuckDB type | Current value | Meaning |
| --- | --- | ---: | --- |
| `data_version` | `BIGINT` | `1` | Schema/cleaning version number (`DATA_VERSION`). |
| `source_rows` | `BIGINT` | `102,599` | Total rows read from `Airbnb_Open_Data.csv`. |
| `duplicate_rows` | `BIGINT` | `541` | Exact duplicate rows removed during deduplication. |
| `unique_listings` | `BIGINT` | `102,058` | Row count in `airbnb_data` after deduplication. |
| `missing_borough` | `BIGINT` | `29` | Cleaned listings with a null `neighbourhood_group`. |
| `missing_reviews_per_month` | `BIGINT` | `15,818` | Cleaned listings with a null `reviews_per_month`. |
| `invalid_availability` | `BIGINT` | `3,185` | Cleaned listings whose source `availability 365` fell outside `0–365`. |
| `missing_availability` | `BIGINT` | `448` | Cleaned listings whose source `availability 365` was already null. |
| `invalid_minimum_nights` | `BIGINT` | `13` | Cleaned listings whose source `minimum nights` was below `1`. |

## Dashboard denominators

| Metric | Calculation |
| --- | --- |
| Listings | Count of distinct listing IDs in the active supply selection. |
| Distinct hosts | Count of distinct host IDs in the active supply selection. |
| Verified hosts | Distinct hosts with at least one selected listing marked `verified` divided by distinct hosts in the selection. |
| Room-type share | Listings of that type divided by all listings in that borough. |
| Average available days | Mean of valid, recorded `availability_365` values among listings with a known borough. |

[Dashboard guide](../dashboard.md) · [Documentation index](../README.md)
