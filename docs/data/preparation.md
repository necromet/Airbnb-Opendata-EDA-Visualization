# Data preparation

The project uses the bundled `Airbnb_Open_Data.csv` from Arian Azmoudeh’s NYC listings dataset. It contains 102,599 source rows. The collection date is unspecified. [Airbnb Open Data on Kaggle](https://www.kaggle.com/datasets/arianazmoudeh/airbnbopendata)

## Build the database

After installing dependencies, run this command from the project root. [Local setup](../../README.md#run-locally)

```bash
python prepare_data.pyDat
```

The command builds `airbnb.db` and prints the source, deduplication, and availability counts. Run it again when the CSV changes.

## Cleaning rules

1. Remove exact duplicate source rows. Reject an empty dataset, missing listing IDs, or IDs shared by conflicting rows.
2. Normalize column names and correct `manhatan` to `Manhattan` and `brookln` to `Brooklyn`. Drop the source `license` column from the prepared table.
3. Parse `price` and `service_fee` as numeric currency amounts and convert `instant_bookable` to a nullable Boolean.
4. Flag availability outside 0–365 days and set those values to missing. Treat minimum stays below one night as missing.
5. Write the cleaned table and audit to a temporary DuckDB file. Replace the local database after the build completes.

The notebook calls the same `clean_listings()` function for its exploratory queries. [Preparation script](../../prepare_data.py) · [Exploratory notebook](../../data_preparation.ipynb)

## Audit of the bundled CSV

| Check | Count |
| --- | ---: |
| Source rows | 102,599 |
| Exact duplicates removed | 541 |
| Unique listings | 102,058 |
| Missing borough | 29 |
| Missing reviews per month | 15,818 |
| Availability outside 0–365 days | 3,185 |
| Availability already missing in the source | 448 |
| Minimum stay below one night | 13 |

The field-level counts apply after deduplication. A listing can contribute to multiple checks.

## DuckDB output

| Table | Contents |
| --- | --- |
| `airbnb_data` | One row per listing ID. `id` is the primary key. `availability_invalid` preserves the out-of-range flag after the value is cleared. |
| `data_quality` | One audit row with the data version and counts above. |

[Data dictionary](dictionary.md) · [Exploratory data analysis](../analysis/eda.md) · [Documentation index](../README.md)
