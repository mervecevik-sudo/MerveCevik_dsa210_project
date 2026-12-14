# DSA210 course-material audit and project alignment

**Sources inspected:** All 20 slide-deck PDFs in the 10 uploaded Week archives (1,330 PDF pages/slides), the associated Python notebooks and the two-page project instructions. The lists below summarize relevant lecture content, not every teaching example.

| Archived week | Slide deck(s) reviewed | Core lecture themes | Project application |
|---|---|---|---|
| 01 | Course-Introduction (19 pages); Introduction-to-EDA (58); OV W1b (93) | Individual project, question–data–methods, data provenance, EDA, outliers/missingness, groupby, visual design | Operationalize personal data; check sensor duplicates, dates and non-observation. |
| 02 | Data-Visualization (51); OV W2b (115) | Chart grammar, distributions, longitudinal plots, axes, accessibility, covariance/correlation | Cycle-aligned profiles, honest axes, visualized uncertainty. |
| 03 | Probability-Review (75); OV W3 (71); extension (6) | Conditional probability, independence, distributions, expectation, KDE/KL | Distinguish marginal patterns from cycle-conditioned patterns; understand repeated dependence. |
| 04 | Hypothesis-Testing Foundations (86) | Null world, randomization, p-values, error rates, observational warnings | State null precisely; naive day-shuffling invalid under serial dependence. |
| 05 | Comparing Groups with Chi-Square (53); OV W5 (63) | Chi-square GOF/independence, randomization foundations | Only optional categorical summaries; independence assumptions make day-level chi-square problematic. |
| 06 | Hypothesis-Testing-in-Practice (130); OV W6 (46) | One-sample/two-sample/paired tests, Mann–Whitney, ANOVA, Kruskal–Wallis, Kendall tau, effect and power | Primary paired-cycle comparisons, uncertainty and repeated-measure cautions. |
| 07–08 | Supervised-Learning-I-Regression (69); OV W7 (76); OV W8 (50) | Regression, Ridge, training/test, leakage, cross-validation, k-NN/decision trees | Small, interpretable exploratory model and time-safe holdout. |
| 09 | Supervised-Learning-II-Classification (79) | Logistic, k-NN, trees, forests, metrics | Optional classification of low-activity day with no future information. |
| 11 | Unsupervised-Learning-II-Dimensionality-Reduction (75); OV W11 (37) | PCA, SVD, MDS, t-SNE, UMAP | Not needed; too few interpretable predictors for meaningful dimension reduction. |
| 12 | Causal-Inference (78) | Observational vs experimental evidence, confounders, potential outcomes, matching/weighting | Association-only claims; identify weekday, routine and seasonal confounders. |

**Material not provided:** A standalone Week 07 or Week 10 archive, though the OV W7 deck is bundled inside Week 08. Week 10 clustering and Week 13 time-series forecasting are mentioned in the course roadmap but their slide decks were not supplied.

**Specific slide-level anchors:**
- MYA Intro-to-EDA pp. 17 (temporal data), 49 (quality checklist), 53 (missing data handling).
- MYA Data-Visualization pp. 40 (misleading axes), 43 (uncertainty), 46 (takeaway titles).
- MYA Hypothesis-Testing Foundations pp. 28 (shuffle/null), 83 (p-value mistakes).
- MYA Hypothesis-Testing-in-Practice pp. 12–32 (t-tests and pairing), 70 (rank tests), 100 (Kruskal–Wallis), 125 (power).
- MYA Supervised-Learning-I pp. 45, 50 (generalization/test contamination), 55 (data leakage), 58 (MAE/RMSE), 65 (ML workflow).
- MYA Causal-Inference pp. 3, 40, 71, 78 (association, confounding, adjustment, humility).

**Integrity note:** The paired-cycle approach and grouping logic are a methodological adaptation of the lectures' paired-design concepts; the professor did not provide a slide explicitly prescribing N-of-1 menstrual-cycle analysis. Avoid falsely attributing this particular design to the slides.
