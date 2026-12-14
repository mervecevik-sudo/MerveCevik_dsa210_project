"""Private within-cycle descriptive statistics (not a causal estimate or p-value)."""
from pathlib import Path
import argparse
import pandas as pd


def summarize(df:pd.DataFrame) -> pd.DataFrame:
    required=['cycle_start_date','early_cycle','mid_cycle_reference','steps','partner_messages_sent']
    missing=set(required)-set(df)
    if missing: raise ValueError(f'Missing columns: {sorted(missing)}')
    d=df.copy()
    # A day's cycle period must not be treated as an independent 'person'.
    d['cycle_start_date']=pd.to_datetime(d['cycle_start_date'],errors='coerce')
    d=d.loc[d['early_cycle'].astype(str).str.lower().isin(['true','1']) |
            d['mid_cycle_reference'].astype(str).str.lower().isin(['true','1'])].copy()
    d['part']=d['early_cycle'].astype(str).str.lower().map({'true':'early','1':'early'}).fillna('middle')
    result=[]
    for var in ['steps','partner_messages_sent']:
        x=d.groupby(['cycle_start_date','part'])[var].agg(['mean','count']).unstack('part')
        if not {'early','middle'} <= set(x['mean'].columns): continue
        valid=x[(x[('count','early')]>=4) & (x[('count','middle')]>=10)]
        for start,row in valid.iterrows():
            result.append({'cycle_start_date':start.date().isoformat(),
                           'outcome':var,'early_mean':row[('mean','early')],
                           'middle_mean':row[('mean','middle')],
                           'paired_difference':row[('mean','early')]-row[('mean','middle')]})
    return pd.DataFrame(result)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input',type=Path,required=True)
    p.add_argument('--output',type=Path,default=Path('outputs/private/cycle_summary.csv'))
    a=p.parse_args(); d=summarize(pd.read_csv(a.input))
    a.output.parent.mkdir(parents=True,exist_ok=True); d.to_csv(a.output,index=False)
    print(d.groupby('outcome')['paired_difference'].agg(['count','mean','median']))
    print(f'Private cycle-level results written to {a.output}')

if __name__=='__main__': main()
