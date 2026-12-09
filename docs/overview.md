# Project overview

NYC Airbnb Supply Explorer answers a descriptive question about the bundled listing dataset. How does the mix of entire homes, private rooms, shared rooms, and hotel rooms vary across New York City’s boroughs?

Of the 43,558 Manhattan listings, 26,331 were entire homes or apartments (60.5%). Queens had 7,712 private rooms among 13,197 listings (58.4%). The dashboard presents the same counts and shares through borough and room-type filters. [Exploratory data analysis](analysis/eda.md) · [Dashboard guide](dashboard.md)

## How the project fits together

| Stage | Input and output |
| --- | --- |
| Data preparation | pandas cleans the bundled CSV and writes 102,058 unique listings and a one-row audit to DuckDB. |
| Exploratory analysis | The notebook uses the shared cleaning function and DuckDB SQL to compare boroughs, room types, and numeric fields. |
| Dashboard | Streamlit reads the prepared database and uses Plotly to show listing supply and calendar availability. |
| Review comparisons | SciPy and statsmodels compare reviews per month across existing listing settings. |

The source collection date is unspecified. The findings describe the bundled listings, and the statistical comparisons describe review activity among the recorded groups. [Data source and audit](data/preparation.md) · [Review methods](analysis/ab-testing.md)

[Run locally](../README.md#run-locally) · [Documentation index](README.md)
