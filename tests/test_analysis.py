from unittest import TestCase

import pandas as pd

from listing_analysis import compare_cancellation_policies, compare_instant_booking, verified_host_share


class AnalysisTests(TestCase):
    def test_host_share_counts_each_host_once(self):
        listings = pd.DataFrame({
            "host_id": [10, 10, 11, 12],
            "host_identity_verified": ["verified", "verified", "unconfirmed", None],
        })
        self.assertEqual(verified_host_share(listings), 1 / 3)
        self.assertIsNone(verified_host_share(listings.iloc[:0]))

    def test_welch_interval_uses_enabled_minus_disabled_direction(self):
        result = compare_instant_booking(pd.Series([9, 10, 11, 12]), pd.Series([1, 2, 3, 4]))
        interval = result.confidence_interval()
        self.assertAlmostEqual((interval.low + interval.high) / 2, 8)
        self.assertGreater(interval.low, 0)
        self.assertIsNone(compare_instant_booking(pd.Series([1]), pd.Series([1, 2])))

    def test_tukey_uses_one_result_per_pair_and_the_reported_direction(self):
        reviews = pd.DataFrame({
            "cancellation_policy": ["flexible"] * 3 + ["moderate"] * 3 + ["strict"] * 3,
            "reviews_per_month": [0, 1, 0, 10, 11, 10, 20, 21, 20],
        })
        result, pairs = compare_cancellation_policies(reviews)
        self.assertLess(result.pvalue, 0.05)
        self.assertEqual(len(pairs), 3)
        self.assertTrue(pairs["reject"].all())
        pair = pairs.set_index(["group_t", "group_c"]).loc[("strict", "flexible")]
        self.assertAlmostEqual(pair["meandiff"], 20)

        reviews["reviews_per_month"] %= 10
        result, pairs = compare_cancellation_policies(reviews)
        self.assertAlmostEqual(result.pvalue, 1)
        self.assertIsNone(pairs)
