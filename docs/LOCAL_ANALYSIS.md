# Private daily analysis on macOS

The tracked notebook always uses synthetic inputs, even if private files exist. The private launcher reuses its coverage, descriptive statistics, cycle profiles and paired comparison cells in a temporary notebook outside Git. Neither workflow changes the study windows.

## 1. Prepare a local directory

In Terminal, run the following command. In Finder, press **Shift–Command–G** and enter `~/DSA210-private/daily` to open it. Use a local folder outside Git and any shared or synced storage.

```bash
mkdir -p -m 700 "$HOME/DSA210-private/daily"
```

Place just these three privacy-reduced daily tables there. Use UTF-8, commas, one header row, and exactly the following fields in any order. Use regular files, not links. The loader rejects additional columns to keep text, names and identifiers out of the workflow.

| Filename | Required columns |
| --- | --- |
| `dsa210_health_daily_private.csv` | `date,steps,is_partial_day,cycle_start_date,cycle_day,period_flow_recorded` |
| `whatsapp_daily_activity_anonymized.csv` | `date,messages_sent` |
| `instagram_daily_PRIVATE.csv` | `date,instagram_likes,instagram_saves,instagram_post_comments,instagram_reel_comments,instagram_liked_comments` |

- Use one unique local calendar date per row, formatted `YYYY-MM-DD`. Use the same timezone across sources before aggregation. Resolve device overlaps, coverage boundaries and ambiguous midnight events upstream.
- Counts are nonnegative whole numbers. Use empty fields for unobserved values. Keep zeros for covered days with zero recorded events. Check Instagram coverage before using prefilled zeros. The loader cannot distinguish an incorrect zero from a measured zero.
- Set `is_partial_day` to 0 or 1 on every Health row. Use 0, 1 or blank for `period_flow_recorded`. A missing log does not establish absence of bleeding. Use the same date format for onset and count onset as day 1. Unknown timing may stay blank.
- WhatsApp counts cover outgoing messages in the selected long-running chat. Instagram categories stay separate. Never provide messages, HTML archives, XML, media or ZIPs.

## 2. Launch from the repository root

Use the Python environment with the repository dependencies. On this Mac, the tests used Anaconda. If setting up another environment, install the dependencies there with `python -m pip install -r requirements.txt` first.

```bash
cd "$HOME/Documents/GitHub/MerveCevik_dsa210_project"
/opt/anaconda3/bin/python scripts/local_analysis.py --private-dir "$HOME/DSA210-private/daily"
```

The required argument accepts another absolute directory outside Git. Missing files or validation failures stop the launch. The launcher does not search for alternatives or silently substitute synthetic records.

Open **Private_EDA.ipynb** in the new local JupyterLab session and select **Run → Run All Cells**. Review the coverage table first. Completed Health dates form the Part I calendar. The combined notebook requires all three validated files and at least one completed Health day. The digital dates can fall entirely outside that calendar. In that case Part I retains steps and reports missing digital outcomes. Unmatched rows, calendar gaps and incomplete timing are counted separately. Missing observation rates use retained days as the denominator. Descriptive statistics skip missing values. Incomplete timing is excluded only from cycle analyses. The paired unit remains a cycle with at least four observed days on days 1–5 and ten on days 8–20 for each outcome.

## 3. Close the private session

The launcher binds to loopback and places the notebook in a temporary directory. Its Jupyter save hook clears cell outputs, execution counts, attachments and metadata. If cleanup fails or outputs remain, Jupyter rejects the save. Keep the session open only long enough to shut it down safely. Git also ignores the exact filename `Private_EDA.ipynb` at any depth. Renamed copies are outside that rule. The analysis does not print daily rows or write result files. Results are visible on screen and remain sensitive. Never paste values into cell source, share the session, download results, export the notebook or move it into the repository. Manual exports, screenshots, browser history and operating system backups are outside the save hook.

Stop the kernel, close the tab and press **Control–C** in Terminal, confirming shutdown if prompted. Normal shutdown removes the temporary directory. Closing the tab alone leaves the server running. If interrupted unexpectedly, temporary files may remain. Keep the original daily CSVs private.

## Reading the two private analyses

**Part I — The Invisible Cycle** retains the completed Health calendar and the original paired windows. The coverage table counts dates shared by both digital files and the subset also present on the completed Health calendar. A shared date can still contain blank counts.

**Part II — Scroll or Socialize?** uses the intersection of WhatsApp and Instagram dates. Explicitly incomplete dates are excluded. Missing Health rows, steps or cycle labels do not exclude a digital pair. This avoids selecting digital behavior by cycle coverage. Verify that both exports cover complete local days, including any dates beyond Health coverage. This analysis does not adjust for cycle timing or establish statistical independence.

For likes and saves separately, review the paired-day count, missing pairs, daily means and medians. The descriptive Pearson correlation uses the existing within-month centering of log(1 + count) on the same paired dates, with at least 25 observations and within-month variation in both measures. The digital date range can differ from the original Health-matched analysis. Do not interpret differences as changes in behavior without checking coverage.

For privacy, each density plot requires at least 25 complete pairs, the same sample threshold used for the correlation. Only bins containing at least three days are displayed. If no bin qualifies, the plot is hidden. The plots use recorded counts. All valid pairs still contribute to the descriptive statistics and eligible correlations, including observations in hidden bins. A blank area can therefore represent sparse observations.
