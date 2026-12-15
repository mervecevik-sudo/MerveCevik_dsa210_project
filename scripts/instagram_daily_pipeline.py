"""Build private daily Instagram counts and exploratory DSA210 summaries.

Inputs are local Meta HTML archive files and an already-prepared daily Health/WhatsApp CSV.
This script extracts only timestamps from Instagram HTML; no names, links, comments,
post captions, account IDs or messages are written to the output files.

Run: python dsa210_instagram_pipeline.py --instagram-dir PATH --health-whatsapp PATH --output-dir PATH
"""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import datetime, timedelta, date
from pathlib import Path
import re
import json
import math

import numpy as np
from scipy import stats

FORMAT = '%b %d, %Y %I:%M %p'
FOOTER = re.compile(rb'<div class="_3-94 _a6-o">\s*([^<]{4,75})</div>')
TIMECELL = re.compile(rb'>Time</td>\s*<td[^>]*>([^<]{4,75})</td>')
LIKED_COMMENT = re.compile(rb'<div>([A-Z][a-z]{2} \d\d?, 20\d\d \d\d?:\d\d [ap]m)</div>')
FILES = {
    'instagram_likes': ('liked_posts.html', FOOTER),
    'instagram_saves': ('saved_posts.html', FOOTER),
    'instagram_post_comments': ('post_comments_1.html', TIMECELL),
    'instagram_reel_comments': ('reels_comments.html', TIMECELL),
    'instagram_liked_comments': ('liked_comments.html', LIKED_COMMENT),
}


def extract_timestamps(path, pattern):
    """Read only matching timestamp values. Identical minute timestamps remain separate events."""
    data = Path(path).read_bytes()
    out = []
    for matched in pattern.finditer(data):
        raw = matched.group(1).decode('ascii', errors='ignore').strip()
        try:
            out.append(datetime.strptime(raw, FORMAT))
        except ValueError:
            continue
    return out


def read_csv_by_date(path):
    out = {}
    with open(path, newline='', encoding='utf-8') as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            key = r.get('date') or ''
            try:
                parsed = date.fromisoformat(key)
            except ValueError:
                raise ValueError(f'Invalid daily date at row {line}. Expected YYYY-MM-DD.') from None
            if parsed.isoformat() != key:
                raise ValueError(f'Expected YYYY-MM-DD at row {line}.')
            if key in out:
                raise ValueError(f'Duplicate daily date at row {line}. Review the input CSV.')
            out[key] = r
    return out


def daterange(a, b):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


def write_csv(path, data, columns):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        for row in data:
            w.writerow({k: row.get(k, '') for k in columns})


def num(x):
    if x is None or str(x).strip() == '':
        return math.nan
    return float(x)


def pair_by_cycle(rows, outcome, first=range(1, 6), reference=range(8, 21)):
    cycles = defaultdict(dict)
    for r in rows:
        if not r.get('cycle_start_date') or not r.get('cycle_day'):
            continue
        day = int(r['cycle_day'])
        if day not in first and day not in reference:
            continue
        v = num(r.get(outcome))
        if not math.isfinite(v):
            continue
        cycles[r['cycle_start_date']][day] = v
    pairs = []
    for c, days in sorted(cycles.items()):
        a = [days[x] for x in first if x in days]
        b = [days[x] for x in reference if x in days]
        if len(a) >= 4 and len(b) >= 10:
            pairs.append(dict(cycle=c, outcome=outcome, early=float(np.mean(a)), middle=float(np.mean(b)), difference=float(np.mean(a) - np.mean(b))))
    return pairs


def test_pairs(pairs, rng):
    vals = np.array([p['difference'] for p in pairs], dtype=float)
    n = len(vals)
    if n < 5:
        return dict(n=n, mean_diff=None, median_diff=None, ci_low=None, ci_high=None, permutation_p=None, positive_cycles=None)
    observed = abs(vals.mean())
    count = 0
    samples = 50000
    for batch_start in range(0, samples, 5000):
        size = min(5000, samples - batch_start)
        signs = rng.choice(np.array([-1, 1]), size=(size, n))
        count += int(np.sum(abs((signs * vals).mean(axis=1)) >= observed - 1e-12))
    perm_p = (count + 1) / (samples + 1)
    idx = rng.integers(0, n, (20000, n))
    means = vals[idx].mean(axis=1)
    lo, hi = np.quantile(means, [.025, .975])
    return dict(n=n, mean_diff=round(float(vals.mean()), 3), median_diff=round(float(np.median(vals)), 3), ci_low=round(float(lo), 3), ci_high=round(float(hi), 3), permutation_p=round(float(perm_p), 6), positive_cycles=int((vals>0).sum()))


def fdr_bh(pairs):
    order = sorted(range(len(pairs)), key=lambda i: pairs[i]['permutation_p'])
    m = len(order)
    q = [None] * m
    best = 1.0
    for rank_0 in range(m - 1, -1, -1):
        i = order[rank_0]
        best = min(best, pairs[i]['permutation_p'] * m / (rank_0 + 1))
        q[i] = round(best, 6)
    return q


def monthly_centered_corr(rows, x, y):
    xx=[]; yy=[]; months=[]
    for r in rows:
        x0 = num(r.get(x)); y0 = num(r.get(y))
        if not math.isfinite(x0) or not math.isfinite(y0):
            continue
        xx.append(math.log1p(x0)); yy.append(math.log1p(y0)); months.append(r['date'][:7])
    if len(xx) < 25:
        return dict(n=len(xx), r=None)
    xarr = np.array(xx); yarr = np.array(yy)
    dates = np.array(months)
    for m in set(months):
        mask = dates == m
        xarr[mask] -= float(xarr[mask].mean())
        yarr[mask] -= float(yarr[mask].mean())
    if np.std(xarr) <= 0 or np.std(yarr) <= 0:
        return dict(n=len(xx), r=None)
    return dict(n=len(xx), r=round(float(np.corrcoef(xarr, yarr)[0, 1]), 4))


def main(insta_dir, health_csv, output_dir, end_date: date):
    insta_dir = Path(insta_dir); output_dir = Path(output_dir)
    health = read_csv_by_date(health_csv)
    rng = np.random.default_rng(210)
    events = {}
    metadata = {}
    for col, (file_name, pattern) in FILES.items():
        p = insta_dir / file_name
        if not p.is_file():
            raise FileNotFoundError(f'Missing {p}')
        values = [v for v in extract_timestamps(p, pattern) if v.date() <= end_date]
        annual = Counter(v.year for v in values)
        events[col] = values
        metadata[col] = {
            'count': len(values),
            'first_date': min(values).date().isoformat() if values else None,
            'last_date': max(values).date().isoformat() if values else None,
            **{f'count_{year}': annual[year] for year in sorted(annual)},
        }
    # Avoid overlap: saved_collections is not added to saved_posts; reel comments separate.
    counts = {col: Counter(v.date().isoformat() for v in entries) for col, entries in events.items()}
    all_dates = [t.date() for vs in events.values() for t in vs]
    if not all_dates:
        raise ValueError('No Instagram events on or before the selected end date.')
    start = min(all_dates)
    insta_cols = ['date'] + list(FILES)
    instagram_daily = [dict(date=d.isoformat(), **{col: counts[col][d.isoformat()] for col in FILES}) for d in daterange(start, end_date)]

    integrated = []
    for r in instagram_daily:
        date_str = r['date']
        if date_str not in health:
            continue
        h = health[date_str]
        if h.get('is_partial_day') == '1':
            continue
        integrated.append({**h, **r})
    if not integrated:
        raise ValueError('No completed Health dates overlap the Instagram calendar.')
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / 'instagram_daily_PRIVATE.csv', instagram_daily, insta_cols)
    merged_cols = list(dict.fromkeys(list(health[next(iter(health))].keys()) + insta_cols))
    write_csv(output_dir / 'integrated_daily_PRIVATE.csv', integrated, merged_cols)

    outcomes = ['steps','partner_messages_sent','instagram_likes','instagram_saves','instagram_post_comments']
    all_pairs = []
    test_results = {}
    for outcome in outcomes:
        pairs = pair_by_cycle(integrated, outcome)
        all_pairs += pairs
        test_results[outcome] = test_pairs(pairs, rng)
    q_outcomes = outcomes[:4]
    # Short windows may lack enough cycles for one or more planned tests.
    p_results = [test_results[x] for x in q_outcomes]
    if any(result['permutation_p'] is None for result in p_results):
        qvalues = [None] * len(q_outcomes)
    else:
        qvalues = fdr_bh(p_results)
    for x, q in zip(q_outcomes, qvalues):
        test_results[x]['fdr_bh_q'] = q
    write_csv(output_dir / 'cycle_level_comparisons_PRIVATE.csv', all_pairs, ['cycle','outcome','early','middle','difference'])

    corrs = {}
    for x, y in [
        ('instagram_likes','partner_messages_sent'),
        ('instagram_likes','steps'),
        ('instagram_saves','partner_messages_sent'),
        ('partner_messages_sent','steps'),
    ]:
        corrs[x + '_vs_' + y] = monthly_centered_corr(integrated, x, y)

    # How many days with no event, and year-level coverage within the shared analysis period?
    coverage = {}
    for col in FILES:
        coverage[col] = dict(nonzero_days=sum(int(r[col]) > 0 for r in integrated), total_days=len(integrated))
    year_coverage = {}
    for yr in sorted({row['date'][:4] for row in integrated}):
        r = [row for row in integrated if row['date'].startswith(yr)]
        year_coverage[yr] = {
            'days': len(r),
            'liked_events': sum(int(row['instagram_likes']) for row in r),
            'days_with_likes': sum(int(row['instagram_likes'])>0 for row in r),
            'saved_events': sum(int(row['instagram_saves']) for row in r),
        }

    summary = {
        'source': 'Only timestamp fields from Instagram HTML files and pre-existing private Health/WhatsApp daily table',
        'analysis_end_date': end_date.isoformat(),
        'instagram_metadata': metadata,
        'integrated_start': integrated[0]['date'],
        'integrated_end': integrated[-1]['date'],
        'integrated_days': len(integrated),
        'partner_nonmissing_days': sum(bool(r['partner_messages_sent']) for r in integrated),
        'coverage': coverage,
        'by_year': year_coverage,
        'paired_tests': test_results,
        'month_centered_daily_correlations': corrs,
        'notes': [
            'Instagram likes/saves represent logged interactions, NOT screen time or total passive consumption.',
            'Event-free days mean zero events recorded in these exports, NOT necessarily no Instagram use.',
            'Unknown Meta timestamp timezone: dates near midnight could be offset relative to Health and WhatsApp.',
            'WhatsApp partner messages are one selected conversation, NOT all interpersonal communication.',
            'Paired contrasts: cycle days 1-5 minus 8-20; >=4 early and >=10 reference days per cycle.',
            'Exploratory sign-flip permutation p-values, bootstrap CIs over cycles and BH correction of first 4 comparisons.',
            'Time trends, changing routines, measurement gaps and unmeasured factors limit causal interpretation.',
            'Daily correlations: Pearson on month-demeaned log(1+x) outcomes. Descriptive only.',
            'All records are private; public GitHub should contain only code and carefully reviewed aggregate visualizations.',
        ],
    }
    (output_dir / 'exploratory_summary_PRIVATE.json').write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--instagram-dir', required=True)
    parser.add_argument('--health-whatsapp', required=True)
    parser.add_argument('--output-dir', required=True)
    parser.add_argument('--end-date', required=True, type=date.fromisoformat,
                        help='Last confirmed complete Instagram day, inclusive (YYYY-MM-DD)')
    args=parser.parse_args()
    main(args.instagram_dir, args.health_whatsapp, args.output_dir, args.end_date)
