import pandas as pd
from scipy import stats
from statsmodels.stats.multicomp import pairwise_tukeyhsd


ALPHA = 0.05


def room_mix(listings: pd.DataFrame) -> pd.DataFrame:
    known_boroughs = listings.dropna(subset=["neighbourhood_group"])
    counts = (
        known_boroughs.assign(room_type=known_boroughs["room_type"].fillna("Unknown"))
        .groupby(["neighbourhood_group", "room_type"], as_index=False).size()
        .rename(columns={"neighbourhood_group": "borough", "size": "listings"})
    )
    counts["share"] = counts["listings"] / counts.groupby("borough")["listings"].transform("sum")
    return counts


def verified_host_share(listings: pd.DataFrame) -> float | None:
    host_count = listings["host_id"].nunique()
    if not host_count:
        return None
    verified = listings.loc[listings["host_identity_verified"].eq("verified"), "host_id"]
    return verified.nunique() / host_count


def compare_instant_booking(instant: pd.Series, non_instant: pd.Series):
    if min(len(instant), len(non_instant)) < 2 or instant.var() + non_instant.var() <= 0:
        return None
    return stats.ttest_ind(instant, non_instant, equal_var=False)


def compare_cancellation_policies(reviews: pd.DataFrame):
    groups = reviews.groupby("cancellation_policy")["reviews_per_month"]
    samples = [values.to_numpy() for _, values in groups]
    if len(samples) < 2 or min(map(len, samples)) < 2 or groups.var().sum() <= 0:
        return None, None

    result = stats.f_oneway(*samples)
    if result.pvalue >= ALPHA:
        return result, None

    pairs = pairwise_tukeyhsd(reviews["reviews_per_month"], reviews["cancellation_policy"], alpha=ALPHA)
    return result, pairs.summary_frame()
