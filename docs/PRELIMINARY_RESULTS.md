# Preliminary Instagram + Health + WhatsApp results

**Analysis cutoff:** 2026-12-13 (the export date, 2026-12-14, was incomplete). All results are exploratory and observational.

## Data available
The Instagram archive provided 34,858 liked-post timestamps, 3,604 saved-post timestamps, 495 post-comment timestamps, 12 reels-comment timestamps and 231 liked-comment timestamps. **These measure recorded actions, not Instagram screen time.** Saved collection entries were excluded to avoid double counting saves. Entries matching the same minute are not deduplicated because separate events may share a timestamp.

A daily Instagram table was joined to a daily Apple Health/cycle/one-WhatsApp-conversation table. There are **861 completed dates (2024-08-05 to 2026-12-13)** with steps and Instagram interaction counts and **745 dates** with outgoing messages in the longest consistently recorded individual conversation. This one conversation cannot measure all WhatsApp communication.

Instagram liked-post counts are nonzero on 823 of the 861 days. The extraction records 10,641 likes during calendar 2025 and 2,816 from Jan 1 through Dec 13, 2026, so year-to-year behavior and/or recording processes may differ. A zero in the archive means **no recorded action**, not proof of no Instagram use.

## Primary within-cycle paired comparisons
For each recorded cycle, we compared mean daily counts on days **1–5** with days **8–20** of that same cycle. A cycle needed at least four early observations and ten reference observations. The unit for inference is *the cycle*, not a single day. Differences are first period **minus** reference period.

| Measure | Paired cycles | Mean difference | Approx. 95% cycle-bootstrap CI | Two-sided sign-flip p | BH-adjusted q |
|---|---:|---:|---:|---:|---:|
| Steps/day | 30 | -692.8 | [-1756.8, 376.9] | .2234 | .4330 |
| Outgoing messages/day in longest conversation | 25 | -4.00 | [-19.2, 10.4] | .6118 | .6118 |
| Instagram liked posts/day | 30 | -2.09 | [-6.19, 1.79] | .3247 | .4330 |
| Instagram saved posts/day | 30 | -0.25 | [-0.66, 0.11] | .2474 | .4330 |

None of the four contrasts shows compelling evidence of a difference under this operationalization. The permutation sign flips and bootstrap interval assume cycles are suitable repeated blocks; adjacent cycles and changing daily habits can still be correlated. Date-window choices were fixed before this run, but the broader project is exploratory.

## Cross-domain analysis
Pearson correlations on **month-centered log(1+daily count)** observations (descriptive; no causal inference):

- Instagram likes vs outgoing WhatsApp messages: **r = -0.0149**, n = 745.
- Instagram likes vs steps: **r = -0.0763**, n = 861.
- Outgoing WhatsApp messages vs steps: **r = -0.1831**, n = 745.

As a second exploratory model, OLS regressed log(1+outgoing messages) on centered log(1+steps), centered log(1+Instagram likes), a day-1–5 indicator, a steps × early-cycle interaction, month fixed effects and weekday fixed effects. HAC standard errors with lag seven were used to address some short-run serial correlation (not all confounding).

- Steps coefficient **-0.2552** (95% CI -0.3850 to -0.1254, p≈.0001). A 10% higher step count is associated with roughly 2.4% fewer outgoing messages on the same day, *not a causal effect*.
- Instagram likes coefficient **-0.0309** (p=.496): no clear association in this model.
- Early-cycle indicator **-0.2348** (p=.102); steps × early-cycle **-0.3389** (p=.179): no clear evidence that the steps–messaging association differs in the early days.
- 745 observations, R² ≈ 0.236. This is a post-hoc exploratory model, not a validated forecast.

**Preliminary year-split sensitivity:** In simpler, separate regressions controlling for Instagram likes, month and weekday (without the cycle interaction), the step coefficient remains negative in 2025 (n=365, coefficient -0.320, p=.0058) and 2026 (n=347, coefficient -0.334, p=.0008). These are exploratory specification checks, not causal replication.

## Interpretation and next checks
The strongest descriptive pattern here is a **negative association between daily movement and messaging in one long-running personal conversation**. The initial menstrual-cycle contrasts were not statistically persuasive. Neither statement is a diagnosis or a generalized fact about other people.

Further analysis should check: phone carry/step recording changes; unusually active chat days; 2025 vs 2026 subperiods; period-onset timestamp uncertainty; alternate windows; Erasmus or academic routine changes; and whether other long-running conversations replicate the movement–messaging association.

## Privacy
Do not commit raw Instagram HTML, Apple Health XML, cycle-onset dates, individual chat exports, or the `_PRIVATE.csv` files. These files can reveal intimate details even without names. Figures here show aggregate cycle-relative profiles, but should still be reviewed by the user before publication.
