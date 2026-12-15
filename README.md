# The Invisible Rhythms
**Menstrual timing, physical activity, and digital behavior: an N-of-1 longitudinal study**

**DSA210 Course Project · Sabancı University**

> Does behavioral activity change around recorded menstrual-cycle onset, and does the relationship between movement and digital communication vary across a cycle?

## Why this project?

Most personal-analytics projects examine one app or a single behavior. This project joins **three distinct kinds of records from one person's own digital history**—recorded menstrual timing, daily phone-measured steps, and activity metadata from WhatsApp and Instagram—on a common calendar. The novelty is the cross-domain research question and careful within-cycle comparison, **not** a claim to discover a universal biological pattern.

## Data sources and scope

| Source | Measured quantity | What it does *not* measure |
| --- | --- | --- |
| Apple Health | Daily recorded steps; period-onset dates and logged period days | True physical activity if the phone is not carried; confirmed ovulation |
| WhatsApp exports | Time-stamped *sent* messages in selected chats | All social contact, closeness, or social well-being |
| Instagram archive | Dates/times of likes, saves, and comments | Screen time, passive scrolling, or all app activity |

All original archives and date-level observations are kept **locally and privately**. This public repository contains code, methodology, and only reviewed outputs. In particular, no message text, names, health-event dates, bank statements, or individual-day private rows are published.

## Research questions and analysis plan

1. **Within-cycle change:** Are mean daily steps different on recorded cycle days **1–5** compared with days **8–20** of the **same cycle**?
2. **Digital behavior:** Are selected WhatsApp sent-message counts and Instagram interaction counts different over the same intervals?
3. **Cross-domain association (exploratory):** Is daily movement associated with selected-chat messaging after accounting for weekday and month; does the association change near period onset?

For within-cycle comparisons, the **cycle** is the paired unit, not each consecutive day. The workflow includes data quality checks, cycle-level differences, uncertainty intervals, sensitivity analysis, and exploratory regression. Results do **not** establish causation, clinical effects, or generalizability to other people.

## Early findings — exploratory, not final

The initial analysis found small average reductions around cycle onset in steps, selected-chat messages, Instagram likes, and saves, but **none** of these within-cycle contrasts was statistically persuasive with the initial window choices. An exploratory month/weekday-adjusted model found a negative association between steps and outgoing messages **within one long-running conversation**. These findings require robustness checks and should not be interpreted as proof of a menstrual-cycle effect or a causal relationship.

See [Preliminary results](docs/PRELIMINARY_RESULTS.md) for detailed estimates and limitations.

## How to navigate this repository

| Directory | Purpose |
| --- | --- |
| [`scripts/`](scripts/) | Reusable preprocessing and exploratory analysis scripts |
| [`tests/`](tests/) | Tests using synthetic examples, no personal data |
| [`docs/`](docs/) | Research blueprint, methods/course alignment, current preliminary results |
| [`notebooks/`](notebooks/) | [Exploratory analysis](notebooks/01_exploratory_analysis.ipynb) with synthetic data |
| [`figures/`](figures/) | User-approved disclosure-safe figures *(in progress)* |
| [`data/README.md`](data/README.md) | Private-data handling and reproducibility limitations |

## Running the code locally

The notebook and tests run on synthetic data. From the repository root, install dependencies, run the tests and open the notebook in JupyterLab.

```bash
python -m pip install -r requirements.txt
python -m pytest -q
python -m jupyterlab notebooks/01_exploratory_analysis.ipynb
```

For **private daily analysis**, follow the [Mac setup and CSV schema guide](docs/LOCAL_ANALYSIS.md). The tracked notebook stays synthetic. The opt-in launcher opens a temporary JupyterLab notebook outside Git and removes outputs on save.

```bash
python scripts/local_analysis.py --private-dir "$HOME/DSA210-private/daily"
```

To run preprocessing with local copies of *privacy-reduced* daily Health and WhatsApp tables:

```bash
python scripts/prepare_daily.py \
  --health /path/outside/repo/dsa210_health_daily_private.csv \
  --messages /path/outside/repo/whatsapp_daily_activity_anonymized.csv \
  --output data/private/merged_daily.csv
```

For Instagram processing, specify the last complete day as described in the [pipeline guide](docs/INSTAGRAM_PIPELINE.md). Git ignores CSV files by default, including compressed CSVs. The ignore rules are an additional safety layer, **not** a substitute for checking every staged file before commit. Never push raw archives or private CSVs.

## Limitations & research integrity

- Repeated daily observations from one person are temporally dependent.
- Message timestamps represent only exported conversations, and coverage changes across chats and time.
- A day with zero recorded Instagram interactions does not prove zero app use.
- Big life changes, seasonality, exams, travel, phone-carry habits and sleep can confound results.
- Hypotheses and windows should be documented before further exploratory model choices.

## Exploratory behavioral context

The steps–WhatsApp association was negative on weekdays and weekends. The
weekend difference was uncertain, and the annual estimates were similar.
Daily profiles also varied across years, so calendar context matters when
interpreting the clusters. These analyses leave the original hypotheses intact.

Run all three analyses on generated data from the repository root after installing
the requirements. Choose a fresh output folder each time.

```bash
python scripts/behavior_context.py --output-dir "$HOME/dsa210-context-demo"
```

See [Behavioral context](docs/BEHAVIORAL_CONTEXT.md) for the private CSV workflow,
model specifications, cluster diagnostics, findings and limitations.

## Status

**Work in progress.** Initial data preparation and exploratory comparisons have been drafted; the next steps are independent code review, disclosure-safe EDA notebooks, robustness checks, and a concise final presentation.

---
*This project uses only the researcher's personal data and is intended for educational statistical analysis.*
