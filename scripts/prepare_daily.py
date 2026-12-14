"""Join already privacy-reduced Health and WhatsApp daily CSVs, locally only.

This script NEVER reads original message contents or full Apple Health XML.
"""
from pathlib import Path
import argparse
import pandas as pd

REQUIRED_HEALTH = {'date', 'steps', 'is_partial_day', 'cycle_start_date', 'cycle_day', 'period_flow_recorded'}
REQUIRED_MSG = {'date', 'messages_sent'}


def prepare(health: pd.DataFrame, messages: pd.DataFrame) -> pd.DataFrame:
    missing_health = REQUIRED_HEALTH - set(health.columns)
    missing_msg = REQUIRED_MSG - set(messages.columns)
    if missing_health or missing_msg:
        raise ValueError(f"Required columns missing: health={sorted(missing_health)}; messages={sorted(missing_msg)}")
    h, w = health.copy(), messages.copy()
    h['date'] = pd.to_datetime(h['date'], errors='raise')
    w['date'] = pd.to_datetime(w['date'], errors='raise')
    h['cycle_start_date'] = pd.to_datetime(h['cycle_start_date'], errors='coerce')
    if h['date'].duplicated().any() or w['date'].duplicated().any():
        raise ValueError('Duplicate daily dates: review the source rather than summing them silently.')
    # Exclude incomplete today; no false low-activity observation.
    h = h.loc[h['is_partial_day'].eq(0)].copy()
    d = h.merge(w[['date','messages_sent']], on='date', how='left', validate='one_to_one')
    d = d.rename(columns={'messages_sent':'partner_messages_sent'})
    d['cycle_day'] = pd.to_numeric(d['cycle_day'], errors='coerce')
    d['day_of_week'] = d['date'].dt.dayofweek
    d['early_cycle'] = d['cycle_day'].between(1,5)
    d['mid_cycle_reference'] = d['cycle_day'].between(8,20)
    # NaN in messaging means conversation data not observed, NOT zero messages.
    # Observed zeroes in an existing daily row remain zero.
    return d.sort_values('date').reset_index(drop=True)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--health',type=Path,required=True)
    p.add_argument('--messages',type=Path,required=True)
    p.add_argument('--output',type=Path,default=Path('data/private/merged_daily.csv'))
    a=p.parse_args()
    out=prepare(pd.read_csv(a.health),pd.read_csv(a.messages))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(a.output, index=False)
    print(f'Wrote {len(out)} private daily rows to {a.output}')

if __name__=='__main__': main()
