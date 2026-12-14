# DSA210 — The Invisible Rhythms: Research blueprint

**Status:** Research protocol and data feasibility established; inferential testing and modelling not yet finalized. Pilot comparisons are exploratory, not confirmatory.

## 1. Motivation and original contribution
People leave digital traces (messages), physical traces (steps), and self-recorded cycle data in separate systems. This project asks whether these seemingly unrelated within-person measurements exhibit recurring patterns aligned with recorded menstrual-cycle timing. The novelty is in the *personal multi-source longitudinal integration and careful within-cycle comparison*, not the unsupported claim that the biological association is newly discovered.

## 2. Primary and secondary questions
- **Primary descriptive question:** Across complete recorded cycles, do days 1–5 differ in average daily step count from days 8–20 within the same cycle?
- **Secondary question:** Is the same within-cycle contrast evident in outgoing WhatsApp messages within a consistently observed individual chat?
- **Exploratory question:** Does the relationship between daily steps and outgoing messages change in the early-cycle period versus reference days, after checking weekday and major routine changes?

Focus on absolute differences and uncertainty, not solely on p-values.

## 3. Unit of analysis and available data
Daily table with `date`, `steps`, `period_flow_recorded`, `cycle_start_date`, `cycle_day`, `outgoing_messages`, and `weekday`. Cycle is the primary paired/repeated-measures unit. All data are personal records supplied by the researcher.

- Apple Health: 862 daily step rows, 2024-08-05 through 2026-12-14; last day was incomplete on extraction, hence excluded from completed-day analyses. The archive also yields 32 onset dates (first predates the daily step series; 31 are within it).
- Longest individual WhatsApp chat: daily message series, 2024-11-29 through 2026-12-14. This is **not total WhatsApp activity**; call the measure `outgoing messages in the long individual chat`.
- Other chats start at unequal dates. Additional WhatsApp chats are secondary robustness analyses; do NOT interpret the time-varying sum across different chat-extraction windows as a complete social-contact census.
- Instagram event exports are now available. Liked-post, saved-post and comment timestamps are usable as *recorded interactions*, not screen time; the extension is covered in INSTAGRAM_RESULTS.md.
- Bank/Trendyol transaction records are not essential to the primary question. Adding them before validating the core data risks excessive scope.

## 4. Data preparation decisions to document
1. Retain `date` in local timezone. Audit Apple Health timezone and devices before summarizing multiple sensor records.
2. Verify duplicate sources and duration overlaps before counting Health steps; missing phone-worn periods can falsely appear as low physical activity.
3. Exclude incomplete extraction day and explicitly flag low-coverage or highly anomalous days.
4. A WhatsApp export can omit historical messages and can include media placeholders; keep only timestamps of messages sent by the researcher and document included message types.
5. Distinguish **no messages** (0 within a covered date) from **no export coverage** (missing).
6. Use recorded onset to calculate cycle day. Do not equate calendar-estimated cycle phases with measured hormone levels or known ovulation dates.
7. In sensitivity analyses, compare recorded-flow days with other days; do not assume that an unrecorded day was definitely a non-bleeding day.
8. Retain raw health and chat archives in a private local folder, excluded from Git.

## 5. Study design
**Main within-cycle contrast:** Early = cycle days 1–5; Reference = cycle days 8–20. Calculate each cycle's two means, then their difference. Require at least 4 early days and 10 reference days per outcome to include a cycle. Report number of cycles, mean paired difference, median, confidence interval, and a visual of paired differences. Compare alternative windows (days 1–3, 1–6) in *labeled sensitivity analysis* only.

**Inference:** Inspect differences' distribution and dependence. Paired t-test or Wilcoxon signed-rank on **cycle-level contrasts** rather than an independent t-test across individual days. For uncertainty, resample complete cycles, not individual days; communicate assumptions. Weekday or semester changes may confound interpretation. This is an N-of-1 observational study: cycles are repeated blocks, not randomized subjects.

**Exploratory interaction:** Regression of `log1p(outgoing_messages)` on `log1p(steps)`, `early_cycle`, their interaction, weekday indicators, and documented major routine periods. Use cycle-level clustered or block uncertainty and sensitivity checks. This estimates association only. Avoid overclaiming.

**Optional ML:** Compare a baseline using weekday/recent behavior with a model additionally using *currently knowable* cycle features, evaluating later entire cycles held out in chronological order. Report MAE, RMSE, and performance gain versus a trivial baseline. Never use future actual next-onset dates as predictors for future-day prediction. Avoid choosing models based on the held-out test set.

## 6. Pilot feasibility (not final results)
Comparing per-cycle means from the local cleaned datasets (excluding partial day) yielded:

| Outcome | Evaluated cycles | Days 1–5 mean | Days 8–20 mean | Mean within-cycle difference |
|---|---:|---:|---:|---:|
| Steps/day | 30 | 9,395 | 10,088 | -693 |
| Outgoing messages/day in longest chat | 25 | 61.5 | 65.5 | -4.0 |

These initial estimates are **descriptive and hypothesis-generating**. They have not been adjusted for weekday, season, Erasmus period or other changes in routine, and they do not constitute a finding of a causal or hormonal effect.

## 7. Publication-ready visualization plan
1. **Coverage timeline**: show which data source exists on each date (private internal; public display with coarse month resolution).
2. **Distribution of steps / messages**: histograms with median/IQR and outlier checks.
3. **Cycle-aligned trend**: mean daily steps across relative cycle days with variability/uncertainty; do not draw imaginary smooth trends.
4. **Paired difference distribution**: one point per cycle, reference line at zero, mean with interval.
5. **Activity vs communication**: scatter or hexbin colored by early-cycle vs reference periods; weekday controls communicated in caption.
6. **Findings/limitations**: compact one-page visual summary to help peer evaluators see the main insight in under a minute.

## 8. Scope guardrails
**Core:** Steps + recorded cycles + longest consistently covered WhatsApp chat. **Optional:** Other WhatsApp chats for robustness, Instagram event-based activity if usable. **Out-of-scope for first version:** NLP on private conversations, transaction-level spending/sensitive purchases, hormone or medical diagnosis, broad causal claims, elaborate deep learning, and unnecessary PCA/t-SNE for 3–5 interpretable features.

## 9. Public GitHub requirements and privacy
- README, methods, requirements, tested scripts, synthetic test fixtures, safe aggregated plots and reports can be public.
- Private ZIPs, XML, messages, usernames, contact-level timestamps, precise cycle-onset dates and identifiable daily health records must stay out of the public repository, **including commit history**.
- Check Git history with `git ls-files` and `git status` before publishing. Do not rely on deleting files after committing: Git history persists.
- Aggregate tables can still re-identify a single person; review axes/annotations and remove rare dates and exact event references. Provide simulated demonstration data to enable code review without revealing original records.
- Respect third-party privacy: own outgoing message timestamps only; do not publish received message texts/identities.
- Instructor explicitly requires an individual project, public repo at evaluation, no repo renaming after submission, and frequent commits.

## 10. Ordered next actions
1. Freeze title, primary question, cycle comparison and exact operational variable definitions.
2. Run preprocessing and data-coverage audit; create data dictionary and private daily merged data.
3. Create initial EDA and cycle-aligned visualizations; assess outliers, missingness, routine changes.
4. Run paired-cycle tests, interval estimates and documented sensitivity analyses.
5. If signal and time justify it, fit a simple interaction regression and one time-safe ML baseline.
6. Assemble concise README with 3–5 compelling figures, transparent limitations and clear insight.

## 11. Success criteria
The final repo answers a clear research question, includes replicable preprocessing code, makes the study unit and null hypothesis explicit, avoids misleading p-values or leakage, reports uncertainty and limitations, and lets a reviewer understand the project within 60 seconds of reading the README.
