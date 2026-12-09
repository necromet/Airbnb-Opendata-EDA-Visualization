import pandas as pd
import plotly.express as px
import streamlit as st

from listing_analysis import ALPHA

from .charts import draw_chart


DATASET_URL = "https://www.kaggle.com/datasets/arianazmoudeh/airbnbopendata"


def show_hosts_and_availability(listings: pd.DataFrame, quality: dict[str, int]) -> None:
    st.subheader("Host verification and calendar availability")
    host_column, availability_column = st.columns(2)
    with host_column:
        st.markdown("#### Listing ratings by verification")
        ratings = (
            listings.dropna(subset=["host_identity_verified", "review_rate_number"])
            .groupby("host_identity_verified")["review_rate_number"]
            .agg(["size", "mean"])
            .reset_index()
            .rename(columns={
                "host_identity_verified": "Verification status",
                "size": "Rated listings",
                "mean": "Mean rating",
            })
        )
        st.dataframe(ratings, hide_index=True, column_config={
            "Mean rating": st.column_config.NumberColumn(format="%.2f"),
        })
        st.caption("Each listing contributes one rating. Hosts with multiple listings can contribute multiple ratings.")

    with availability_column:
        st.markdown("#### Average available days by borough")
        calendar = (
            listings.dropna(subset=["neighbourhood_group", "availability_365"])
            .groupby("neighbourhood_group", as_index=False)["availability_365"].mean()
            .sort_values("availability_365")
        )
        fig = px.bar(
            calendar, x="availability_365", y="neighbourhood_group",
            labels={"availability_365": "Average available days", "neighbourhood_group": "Borough"},
        )
        fig.update_yaxes(title=None)
        fig.update_xaxes(range=[0, 365], fixedrange=True)
        draw_chart(fig, "Mean recorded calendar availability in days, by borough.", height=270)
        st.caption(
            "Available days can reflect bookings or host blocks. "
            f"The chart excludes {quality['invalid_availability']:,} out-of-range and "
            f"{quality['missing_availability']:,} missing values, plus listings without a borough."
        )


def show_methods(quality: dict[str, int]) -> None:
    st.subheader("Data and methods")
    st.markdown(
        f"The bundled CSV corresponds to Arian Azmoudeh’s [Airbnb Open Data]({DATASET_URL}) dataset. "
        "The original collection date is unspecified. The analysis describes the bundled dataset."
    )
    st.markdown("#### Data quality")
    audit = {
        "Source rows": quality["source_rows"],
        "Exact duplicate rows removed": quality["duplicate_rows"],
        "Unique listings": quality["unique_listings"],
        "Missing borough": quality["missing_borough"],
        "Missing reviews per month": quality["missing_reviews_per_month"],
        "Out-of-range availability values": quality["invalid_availability"],
        "Missing availability in source": quality["missing_availability"],
        "Minimum-night values below one": quality["invalid_minimum_nights"],
    }
    st.dataframe(pd.DataFrame(audit.items(), columns=["Check", "Count"]), hide_index=True)
    st.markdown(
        "Preparation also standardizes two borough spellings, converts currency fields to numbers, "
        "and treats invalid availability and minimum-night values as missing. "
        "Each listing ID must be unique after exact deduplication."
    )
    st.markdown("#### Statistical methods")
    st.markdown(
        "Welch’s two-sided t-test compares mean reviews per month for instant booking. "
        "One-way ANOVA compares cancellation-policy means, with Tukey’s HSD for pairwise comparisons "
        f"when the overall test crosses the {ALPHA:g} threshold. ANOVA and Tukey assume independent observations "
        "and similar within-group variances. The results are unadjusted for borough, room type, and other potential "
        "confounders, and apply to listings with the relevant values recorded."
    )
    with st.expander("Data dictionary"):
        st.markdown(
            """
- **Listing ID** identifies one listing in the CSV.
- **Borough** is the normalized neighbourhood group.
- **Room type** describes the space offered to guests.
- **Host ID** identifies a host in the CSV. A verified host has at least one selected listing marked verified.
- **Instant booking** records whether the listing is bookable instantly.
- **Cancellation policy** is the listed flexible, moderate, or strict policy.
- **Reviews per month** is the review activity field supplied in the dataset.
- **Review rating** is the listing’s recorded rating on a five-point scale.
- **Availability** counts available calendar days within a 365-day horizon.
            """
        )
