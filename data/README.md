# Data availability and privacy

The source data belong to the researcher and are not shared here. They include sensitive cycle-history, personal device activity, and communications metadata. Raw archives and day-level personal data are **not** included in this repository.

For reproducibility, public scripts document transformations. Tests use synthetic fixtures; the researcher runs analyses locally using private inputs. Review all plots and aggregate tables for re-identification risk before publication.

The `.gitignore` excludes data files by default, but ignore rules do not retroactively remove already committed files. Never use `git add -f` for sensitive files.
