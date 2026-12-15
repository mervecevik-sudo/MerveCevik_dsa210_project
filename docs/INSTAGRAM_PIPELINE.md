# Instagram ingestion instructions (private local workflow)

1. Keep original Meta HTML files in a separate private directory outside the Git repository. Need: `liked_posts.html`, `saved_posts.html`, `post_comments_1.html`, `reels_comments.html`, `liked_comments.html`.
2. Have `dsa210_daily_merged_PRIVATE.csv` ready from the previous Health + WhatsApp pipeline.
3. Set the required `--end-date` to the last verified complete local day of Instagram coverage, inclusive. The example uses the original cutoff. For a new export, verify coverage first and choose a fresh private output directory. Days without events through the cutoff are filled with zeros. Daily Health/WhatsApp keys must be unique YYYY-MM-DD dates. Duplicate dates stop processing before any files are written.

```bash
python scripts/instagram_daily_pipeline.py \
  --end-date 2026-12-13 \
  --instagram-dir /path/to/private/instagram_html \
  --health-whatsapp /path/to/private/dsa210_daily_merged_PRIVATE.csv \
  --output-dir /path/to/private/analysis

python scripts/instagram_regression_plots.py \
  --input /path/to/private/analysis/integrated_daily_PRIVATE.csv \
  --output-dir /path/to/private/analysis
```

The outputs are `instagram_daily_PRIVATE.csv` (daily counts through the cutoff), `integrated_daily_PRIVATE.csv` (matched complete days, 861 in the original analysis), `cycle_level_comparisons_PRIVATE.csv`, `exploratory_summary_PRIVATE.json`, and aggregated PNG profiles.

The cutoff also applies to event metadata. Annual event keys appear for years with events. If any of the four planned tests has fewer than five eligible cycles, all four adjusted q-values remain unavailable to preserve the planned comparison family.

### Privacy and data definitions

- `instagram_likes`: liked-post timestamp count; NOT Instagram usage duration.
- `instagram_saves`: saved-post timestamp count, not saved collections (which overlap).
- `instagram_post_comments`: authored comments on posts; keep their *timestamps only*.
- `instagram_reel_comments`: authored reel comments, counted separately because category overlap with post comments is unknown.
- `instagram_liked_comments`: comment-like timestamps; kept separate from post likes.
- A zero = zero recorded interactions in that archive on that date; it **does not** indicate that the user did not open Instagram.
- Original HTML contains URLs, account IDs, captions and comment text. Only timestamp fields are extracted; none is copied to CSV.
- Meta export timezone display may differ from iPhone's local timezone. Avoid overinterpreting events near midnight; check sensitivity.
- Empty WhatsApp counts before the beginning of that conversation must remain **missing**, not zero.
- Period onset days are calendar labels, **not hormonally confirmed phases**.

### Publication

Do not push anything under `data/raw`, `data/private`, `data/processed` or `outputs/private` to GitHub. Ensure all private files are outside the repository and not in Git history. Validate any public aggregate figures manually before publication.
