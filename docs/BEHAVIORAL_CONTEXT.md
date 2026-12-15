# Behavioral context in The Invisible Rhythms

These exploratory analyses ask whether the association between daily steps
and outgoing WhatsApp counts differs by day type or calendar period, and
which combinations of recorded activities recur. They do not change the
primary cycle comparison or the Instagram–WhatsApp hypotheses.

## Reproduce locally

Run from the repository root in an isolated Python environment. The first
analysis command generates artificial counts and cycle labels entirely in
memory. The second uses only the three reduced daily CSVs described in
[Local analysis](LOCAL_ANALYSIS.md). Use absolute paths on local, unsynced
storage. The output parent must exist. Choose a new directory for each run.

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python scripts/behavior_context.py --output-dir "$HOME/dsa210-context-demo"
python scripts/behavior_context.py \
  --private-dir "$HOME/DSA210-private/daily" \
  --output-dir "$HOME/DSA210-private/context-run-01"
```

The CLI creates an owner-only output directory, rejects existing targets,
paths inside the input folder and paths under Git working trees, and writes
seven summary CSVs and three PNGs. Keep even aggregate files private.
Period labels, small groups and cycle-window summaries can reveal routines.
No day-level assignments, cycle dates or fitted individual records are exported.
If a run fails, discard any partial directory. There is no notebook step.

For close replication, the verified environment used Python 3.14.6, NumPy
2.4.6, pandas 3.0.3, SciPy 1.18.0, statsmodels 0.14.6, scikit-learn 1.9.0,
threadpoolctl 3.5.0 and Matplotlib 3.11.0. The repository allows other versions.
Numerical libraries and fonts can affect ties, last digits and rendering.

## Sample and estimates

The shared daily loader removes explicitly partial days and checks calendar
alignment. All three analyses use a common sample with steps, outgoing
messages, likes and saves present. Recorded zeros remain zeros. Missing days
at the edges shorten coverage. An internal gap or fewer than 90 consecutive
complete days stops the run because the time methods assume daily spacing.
This restriction can select a different sample from the digital-only analysis.

### Weekdays and weekends

`context_models.py` fits OLS for log(1 + outgoing messages) using centered
log(1 + steps), its interaction with Saturday/Sunday, calendar year-month
indicators and day-of-week indicators. The latter absorb the weekend main
effect. The weekday slope plus the interaction gives the weekend slope.
`weekend.csv` reports both slopes and weekend minus weekday, with standard
errors, pointwise 95% intervals and two-sided p-values using linear contrasts.
The main fit uses seven-lag Newey–West HAC covariance, finite-sample
correction and a residual-df t reference. `weekend-interaction.png` pairs
these estimates with unadjusted message means by pooled step tertile.

Sensitivity fits use 14 or 28 lags, a binary day type instead of weekday
indicators, 1st/99th percentile clipping, raw messages per thousand steps,
added log-transformed Instagram counts, or a shared quadratic term (slopes
at mean log steps). Additional fits retain years with at least 180 days or
omit one quarter at a time when at least 90 days remain. Treat omissions
as coefficient diagnostics only. HAC uses adjacent retained observations
even across a deliberately omitted quarter.

### Calendar stability

`periods.csv` gives raw and log-transformed Pearson correlations and adjusted
log slopes for the pooled sample, years with at least 180 days, quarters
with at least 60 days and complete months. These coverage rules generalize
the original exclusion of short calendar fragments. Incomplete eligible
periods may differ seasonally. Each fit adjusts for weekday and any variation
in calendar month. Constant step or message series are skipped.
`year_changes.csv` jointly fits consecutive eligible years with a common
weekday adjustment and reports later minus earlier slopes. Separate annual
fits allow weekday effects to differ, so their difference can disagree with
the joint contrast. `steps-time-stability.png` shows monthly slopes and
quarterly intervals against the pooled estimate. Short-window HAC intervals
are approximate. Period estimates describe variation without a series of
confirmatory tests or multiplicity correction.

### Daily profiles

`context_clusters.py` applies log(1 + count) and standardizes each feature
to unit variance. Euclidean K-means uses 50 starts and seed 210 for each
k from 2 through 6. `selection.csv` compares mean silhouette and adjusted
Rand index (ARI) stability. For each k, 100 resamples draw circular 14-day
blocks with replacement to the original length (seed 210). Each refits
the scaler and model with 10 starts and seed 100 plus the zero-based draw
index. Compare predicted labels with the original partition on all days
and on omitted days only. Columns give the 10th, 50th and 90th percentiles.
Higher ARI means closer agreement up to label permutation. This checks
repeatability within the sample, without establishing future performance.

The four-profile choice is fixed from the original exploratory comparison.
A–D follow ascending median steps. `profiles.csv` gives sizes, raw medians
(unprefixed), means and standardized centroids. `sensitivity.csv` compares
the partition with separately refitted, standardized versions after clipping
or subtracting each calendar month's mean on the log scale. `shares.csv`
and `behavior-profiles.png` show within-group percentages and denominators.
Cycle timing plays no role in fitting. Only cycles with all five early and
thirteen reference days contribute to the 1–5 and 8–20 rows. The exploratory
1–3 subset uses those same cycles. Rows can overlap, have unequal coverage
and do not represent independent observations.

## What the original exploration showed

- Both day types had negative slopes. The weekend estimate was less negative,
  but the interaction interval included zero. The data leave room for both
  weaker and stronger weekend associations.
- Annual slopes were similar and eligible quarterly point estimates were
  negative. Some monthly slopes were positive. The pooled association
  recurred within shorter periods without holding uniformly every month.
- Four profiles had the strongest silhouette in the grid. Two clusters
  were more stable under block resampling. The four profiles distinguished
  low-step days, contrasting levels of Instagram activity and higher-step
  days with few messages. Membership varied substantially across years
  and changed after month centering. Calendar shifts may account for part
  of the separation.

These are associations in one person's records. Changing export coverage,
phone carrying, schedules and other unmeasured factors can influence both
activities. Engagement counts cannot measure screen time. Profiles summarize
days and have no clinical interpretation. Neither the regressions nor the
clustering establish causality.
