import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from prepare_daily import prepare
from cycle_summary import summarize


def test_prepare_preserves_not_observed_and_drops_partial_day():
    health=pd.DataFrame({'date':['2026-12-12','2026-12-13','2026-12-14'],
                         'steps':[1000,2000,500],'is_partial_day':[0,0,1],
                         'cycle_start_date':['2026-12-10']*3,
                         'cycle_day':[3,4,5],'period_flow_recorded':[1,1,1]})
    messages=pd.DataFrame({'date':['2026-12-12'], 'messages_sent':[0]})
    out=prepare(health,messages)
    assert len(out)==2
    assert out.loc[0,'partner_messages_sent']==0
    assert pd.isna(out.loc[1,'partner_messages_sent'])
    assert list(out['early_cycle'])==[True,True]


def test_cycle_summary_requires_actual_comparison_days():
    x=pd.DataFrame({'cycle_start_date':['2026-11-01']*18,
                    'early_cycle':[True]*5+[False]*13,
                    'mid_cycle_reference':[False]*5+[True]*13,
                    'steps':[100]*5+[200]*13,
                    'partner_messages_sent':[10]*5+[20]*13})
    result=summarize(x)
    assert len(result)==2
    assert (result['paired_difference']==-100).sum()==1
    assert (result['paired_difference']==-10).sum()==1
