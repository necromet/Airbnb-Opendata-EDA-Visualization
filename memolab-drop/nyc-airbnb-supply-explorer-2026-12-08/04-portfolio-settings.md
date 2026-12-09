# MemoLab Portfolio Settings (Copy-Paste Reference)

- **Title**: NYC Airbnb Supply Explorer
- **Slug**: `nyc-airbnb-supply-explorer` (`/projects/nyc-airbnb-supply-explorer`)
- **Summary**: End-to-end DuckDB data pipeline, statistical analysis core, and interactive Streamlit dashboard exploring NYC Airbnb room-type supply across five boroughs and observational review activity.
- **Category**: `analytics`
- **Reading Font**: `inter`
- **Languages**: Python, SQL
- **Technologies**: DuckDB, pandas, SciPy, statsmodels, Plotly, Streamlit
- **Tags**: nyc-airbnb, exploratory-data-analysis, duckdb, streamlit, statistical-testing
- **Role**: Data & Analytics Engineering
- **Status**: Completed
- **GitHub**: https://github.com/necromet/Airbnb-Opendata-EDA-Visualization

## Reproducibility Instructions

Requires Python 3.13. Install pinned dependencies via pip install -r requirements.txt, run python prepare_data.py to build airbnb.db from Airbnb_Open_Data.csv, run python -m unittest discover -s tests, and launch python -m streamlit run data_dashboard_and_abtest.py.
