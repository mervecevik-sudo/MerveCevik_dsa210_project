"""Exploratory visuals and a month/weekday-adjusted linear regression.
Only pre-aggregated daily counts are used; no raw private messages are read.
"""
import csv, json, math
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def load(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def numeric(x):
    try: return float(x)
    except (ValueError, TypeError): return math.nan

def plot_cycle(rows, col, title, ylabel, output):
    cycles = defaultdict(dict)
    for row in rows:
        if not row['cycle_start_date'] or not row['cycle_day']:
            continue
        day = int(row['cycle_day'])
        v = numeric(row.get(col))
        if math.isfinite(v):
            cycles[row['cycle_start_date']][day] = v
    valid = {k:v for k,v in cycles.items() if sum(1 for d in range(8,21) if d in v)>=10 and sum(1 for d in range(1,6) if d in v)>=4}
    day_idxs = np.arange(1,21)
    array = []
    for dct in valid.values():
        base = np.mean([dct[d] for d in range(8,21) if d in dct])
        array.append([dct.get(d, np.nan) - base for d in day_idxs])
    X = np.array(array)
    means = np.nanmean(X,axis=0)
    counts = np.sum(np.isfinite(X), axis=0)
    rng = np.random.default_rng(210)
    boot = []
    for i in range(5000):
        sampled = X[rng.integers(0, len(X), len(X))]
        boot.append(np.nanmean(sampled, axis=0))
    low, high = np.nanquantile(np.array(boot), [0.025, 0.975], axis=0)
    # Each point is an average across cycles relative to their own days-8–20 mean.
    fig, ax = plt.subplots(figsize=(9,4.5))
    ax.plot(day_idxs, means, marker='o', markersize=3, linewidth=1.4)
    ax.fill_between(day_idxs, low, high, alpha=.15, label='Cycle bootstrap 95% interval')
    ax.axhline(0, linewidth=1, linestyle='--')
    ax.axvspan(1, 5, alpha=.08)
    ax.set(xlabel='Day since recorded period onset (day 1 = start)', ylabel=ylabel, title=title)
    ax.set_xticks([1,3,5,8,12,16,20])
    ax.legend(loc="best", frameon=False, fontsize=8)
    ax.grid(alpha=.12)
    fig.tight_layout()
    fig.savefig(output, dpi=180)
    plt.close(fig)
    return dict(n_cycles=len(valid), count_at_day1=int(counts[0]), count_at_day20=int(counts[19]), day1_mean=round(float(means[0]),2), day5_mean=round(float(means[4]),2))

def main(input_csv, output_dir):
    base = Path(output_dir)
    base.mkdir(parents=True, exist_ok=True)
    rows=load(input_csv)
    plot_stats = {}
    for col, title, yl, out in [
        ('steps','Physical activity relative to within-cycle reference','Steps relative to day 8–20 mean','dsa210_cycle_profile_steps.png'),
        ('partner_messages_sent','Messaging relative to within-cycle reference','Messages/day relative to day 8–20 mean','dsa210_cycle_profile_whatsapp.png'),
        ('instagram_likes','Instagram likes relative to within-cycle reference','Likes/day relative to day 8–20 mean','dsa210_cycle_profile_instagram.png'),
    ]:
        plot_stats[col] = plot_cycle(rows, col, title, yl, str(base / out))

    # Month- and weekday-adjusted exploratory model, HAC covariance for short-run autocorrelation.
    # log(1+sent msgs) ~ centered log(1+steps) + centered log(1+IG likes)
    # + early cycle + early cycle x steps + month FE + weekday FE.
    try:
        import statsmodels.formula.api as smf
        import pandas as pd
        records=[]
        for r in rows:
            msgs = numeric(r.get('partner_messages_sent')); steps=numeric(r.get('steps')); likes=numeric(r.get('instagram_likes'))
            if not all(math.isfinite(v) for v in [msgs,steps,likes]):
                continue
            if not r.get('cycle_day'):
                continue
            records.append(dict(date=r['date'], month=r['date'][:7], weekday=int(r['day_of_week']), y=np.log1p(msgs), step=np.log1p(steps), likes=np.log1p(likes), early=int(1<=int(r['cycle_day'])<=5)))
        df=pd.DataFrame(records).sort_values('date')
        df['step'] = df['step'] - df['step'].mean()
        df['likes'] = df['likes'] - df['likes'].mean()
        model=smf.ols('y ~ step + likes + early + step:early + C(month) + C(weekday)',data=df).fit(cov_type='HAC',cov_kwds={'maxlags':7})
        params={k: dict(coef=round(float(model.params[k]),4),p=round(float(model.pvalues[k]),4),ci_low=round(float(model.conf_int().loc[k,0]),4),ci_high=round(float(model.conf_int().loc[k,1]),4)) for k in ('step','likes','early','step:early')}
        fitted = dict(n_obs=int(model.nobs), r2=round(float(model.rsquared),3), variables=params, notes='Exploratory descriptive OLS; log1p outcomes, month and weekday fixed effects, HAC lag 7. Not causal or independently validated.')
    except Exception as exc:
        fitted = {'error':str(exc)}
    summary=json.load(open(base/'exploratory_summary_PRIVATE.json'))
    summary['exploratory_regression']=fitted
    summary['cycle_profile_plots']=plot_stats
    with open(base/'exploratory_summary_PRIVATE.json','w',encoding='utf-8') as f: json.dump(summary,f,indent=2,ensure_ascii=False)
    print(json.dumps(dict(regression=fitted,plots=plot_stats),indent=2))

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--input', required=True, help='Previously generated integrated_daily_PRIVATE.csv')
    p.add_argument('--output-dir', required=True)
    a=p.parse_args()
    main(a.input,a.output_dir)
