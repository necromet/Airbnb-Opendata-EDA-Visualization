# Exploratory data analysis

The exploratory notebook uses the same cleaning rules as the dashboard. The tables below describe the 102,058 deduplicated listings in the bundled CSV. [Exploratory notebook](../../data_preparation.ipynb) · [Data preparation](../data/preparation.md)

## Listing supply by borough

| Borough | Listings | Entire homes or apartments | Private rooms |
| --- | ---: | ---: | ---: |
| Manhattan | 43,558 | 60.5% | 37.3% |
| Brooklyn | 41,631 | 49.2% | 48.8% |
| Queens | 13,197 | 38.8% | 58.4% |
| Bronx | 2,694 | 37.9% | 57.9% |
| Staten Island | 949 | 49.9% | 48.5% |

The shares use all listings in each borough as the denominator, including shared rooms and hotel rooms. Twenty-nine listings have an unknown borough and are counted in the dataset total. Manhattan and Brooklyn account for 83.5% of the cleaned listings. Brooklyn was nearly evenly split between entire homes or apartments and private rooms.

## Reviews and availability

| Measure | Listings with a value | Mean | Median |
| --- | ---: | ---: | ---: |
| Reviews per month | 86,240 | 1.375 | 0.740 |
| Available days | 98,425 | 134.5 | 90 |

The mean reviews per month is higher than the median, and roughly 15.5% of listings lack the field. The review comparisons use their own eligible cohorts, which also require the relevant listing setting. Availability summaries use valid calendar values across the cleaned dataset, including any valid values on listings with an unknown borough. [Review comparisons](ab-testing.md) · [Data dictionary](../data/dictionary.md)

## Reproduce the room mix

After building `airbnb.db`, run this query in DuckDB. It matches the notebook’s share calculation. [Build instructions](../data/preparation.md#build-the-database)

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

[Dashboard guide](../dashboard.md) · [Documentation index](../README.md)
