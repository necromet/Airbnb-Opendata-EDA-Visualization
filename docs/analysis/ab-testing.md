# A/B testing and review comparisons

The dashboard’s **Review comparisons** tab compares existing listing groups. Both analyses use reviews per month as the outcome and include listings with a recorded outcome and the relevant setting. They estimate unadjusted associations in the bundled data. A randomized A/B test for booking outcomes would require assigned treatments and measured bookings. [Dashboard guide](../dashboard.md) · [Analysis code](../../listing_analysis.py)

## Instant booking

The two-sided Welch t-test compares the mean for listings with instant booking enabled against the mean for listings with it disabled. Welch’s test allows group variances to differ.

| Instant booking | Eligible listings | Mean reviews per month | Median |
| --- | ---: | ---: | ---: |
| Enabled | 42,901 | 1.379 | 0.75 |
| Disabled | 43,242 | 1.372 | 0.74 |

The estimated difference was **+0.007 reviews per month** (enabled minus disabled), with a **95% confidence interval of −0.017 to +0.030** and **p = 0.583**. The interval includes zero and leaves the direction of the difference uncertain. A total of 15,915 listings lacked one or both required fields.

## Cancellation policy

One-way ANOVA compares the mean across the flexible, moderate, and strict policy groups. The dashboard runs Tukey’s HSD for pairwise differences, adjusted p-values, and simultaneous 95% intervals when the overall p-value is below 0.05.

| Policy | Eligible listings | Mean reviews per month | Median |
| --- | ---: | ---: | ---: |
| Flexible | 28,636 | 1.386 | 0.75 |
| Moderate | 28,861 | 1.382 | 0.75 |
| Strict | 28,673 | 1.360 | 0.73 |

The largest observed gap was **0.026 reviews per month**, and the overall test gave **F = 1.80** and **p = 0.165**. The p-value was above the threshold for the pairwise tests. A total of 15,888 listings lacked one or both required fields.

## Interpretation

Both tests assume independent listing observations. The cancellation-policy tests also assume similar within-group variances. Borough, room type, and other factors may differ between groups, and the comparisons use the subset with the required fields. Supply filters affect the Supply tab only. [Exploratory analysis](eda.md) · [Documentation index](../README.md)
