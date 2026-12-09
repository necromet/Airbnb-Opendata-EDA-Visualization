from pathlib import Path

import duckdb
import pandas as pd
import streamlit as st

from dashboard.details import show_hosts_and_availability, show_methods
from dashboard.reviews import show_review_comparisons
from dashboard.supply import show_supply
from prepare_data import DATABASE_PATH, DATA_VERSION, PROJECT_DIR


@st.cache_data(show_spinner="Loading listings")
def load_data(path: Path, modified_at: int) -> tuple[pd.DataFrame, dict[str, int]]:
    # The modification time invalidates the cache after a database rebuild.
    with duckdb.connect(str(path), read_only=True) as conn:
        report = conn.execute("SELECT * FROM data_quality").df()
        if len(report) != 1 or report.at[0, "data_version"] != DATA_VERSION:
            raise ValueError("Unexpected database version")
        listings = conn.execute("""
            SELECT id, host_id, neighbourhood_group, room_type, construction_year,
                   host_identity_verified, instant_bookable, cancellation_policy,
                   reviews_per_month, review_rate_number, availability_365
            FROM airbnb_data
        """).df()
    return listings, report.iloc[0].to_dict()


def main() -> None:
    title = "NYC Airbnb Supply Explorer"
    st.set_page_config(page_title=title, layout="wide")
    st.html(PROJECT_DIR / "dashboard" / "styles.css")
    st.title(title)
    st.markdown("Compare the mix of room types across New York City’s boroughs.")

    try:
        listings, quality = load_data(DATABASE_PATH, DATABASE_PATH.stat().st_mtime_ns)
    except (FileNotFoundError, duckdb.Error, ValueError):
        st.error("The prepared listing database is missing or unreadable.")
        st.markdown("From the project folder, run the preparation command, then reload this page.")
        st.code("python prepare_data.py", language="bash")
        st.stop()

    supply, reviews, hosts, methods = st.tabs([
        "Supply", "Review comparisons", "Hosts & availability", "Data & methods",
    ])
    with supply:
        show_supply(listings)
    with reviews:
        show_review_comparisons(listings)
    with hosts:
        show_hosts_and_availability(listings, quality)
    with methods:
        show_methods(quality)


if __name__ == "__main__":
    main()
