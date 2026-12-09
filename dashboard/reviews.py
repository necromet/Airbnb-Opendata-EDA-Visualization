import pandas as pd
import streamlit as st

from listing_analysis import ALPHA, compare_cancellation_policies, compare_instant_booking


def _show_group_summary(summary: pd.DataFrame, group: str) -> None:
    st.dataframe(
        summary.rename(columns={
            group: group.replace("_", " ").title(),
            "size": "Listings",
            "mean": "Mean",
            "median": "Median",
            "std": "Std. dev.",
        }),
        hide_index=True,
        column_config={
            column: st.column_config.NumberColumn(format="%.3f")
            for column in ("Mean", "Median", "Std. dev.")
        },
    )


def _show_instant_booking(instant: pd.DataFrame) -> None:
    st.markdown("#### Instant booking")
    booking_status = instant["instant_bookable"].map({True: "Enabled", False: "Disabled"})
    summary = (
        instant.groupby(booking_status)["reviews_per_month"]
        .agg(["size", "mean", "median", "std"])
        .reset_index()
    )
    _show_group_summary(summary, "instant_bookable")

    enabled = instant.loc[instant["instant_bookable"], "reviews_per_month"]
    disabled = instant.loc[~instant["instant_bookable"], "reviews_per_month"]
    result = compare_instant_booking(enabled, disabled)
    if result is None:
        st.info("A mean difference could not be estimated from the available groups.")
        return

    interval = result.confidence_interval()
    st.metric(
        "Mean difference · enabled minus disabled",
        f"{enabled.mean() - disabled.mean():+.3f} reviews/month",
        border=True,
    )
    st.caption(f"95% CI {interval.low:+.3f} to {interval.high:+.3f} · Welch’s t-test, p = {result.pvalue:.3g}")
    if result.pvalue >= ALPHA:
        st.write("The interval includes zero, so this comparison leaves the direction of the difference uncertain.")


def _show_cancellation_policies(policies: pd.DataFrame) -> None:
    st.markdown("#### Cancellation policy")
    summary = (
        policies.groupby("cancellation_policy")["reviews_per_month"]
        .agg(["size", "mean", "median", "std"])
        .reset_index()
    )
    _show_group_summary(summary, "cancellation_policy")

    result, pairs = compare_cancellation_policies(policies)
    if result is None:
        st.info("The available groups could not be compared with one-way ANOVA.")
        return

    means = summary["mean"]
    st.metric("Largest observed gap between means", f"{means.max() - means.min():.3f} reviews/month", border=True)
    st.caption(f"One-way ANOVA · F = {result.statistic:.2f} · p = {result.pvalue:.3g}")
    if pairs is None:
        st.write(
            "The omnibus comparison found insufficient evidence of a difference between "
            f"policy groups at α = {ALPHA:g}."
        )
        return

    st.markdown("##### Tukey pairwise comparisons")
    st.caption("Mean differences are shown as first group minus second group, with simultaneous 95% intervals.")
    st.dataframe(
        pairs.rename(columns={
            "group_t": "First group",
            "group_c": "Second group",
            "meandiff": "Mean difference",
            "p-adj": "Adjusted p",
            "lower": "CI lower",
            "upper": "CI upper",
            "reject": "Significant",
        }),
        hide_index=True,
    )


def show_review_comparisons(listings: pd.DataFrame) -> None:
    st.subheader("Reviews per month by listing setting")
    st.markdown(
        "These observational comparisons cover the full dataset. Reviews per month measures review activity. "
        "Booking counts and randomized assignments are unavailable."
    )

    reviews = listings.dropna(subset=["reviews_per_month"])
    instant = reviews.dropna(subset=["instant_bookable"])
    policies = reviews.dropna(subset=["cancellation_policy"])
    booking, policy = st.columns(2)
    with booking:
        _show_instant_booking(instant)
    with policy:
        _show_cancellation_policies(policies)

    excluded_instant = len(listings) - len(instant)
    excluded_policy = len(listings) - len(policies)
    st.caption(
        f"Rows without the outcome or group field are excluded from that comparison "
        f"({excluded_instant:,} for instant booking and {excluded_policy:,} for cancellation policy)."
    )
