import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from instagram_daily_pipeline import extract_timestamps, FOOTER, pair_by_cycle


def test_extract_times_without_reading_content(tmp_path):
    f=tmp_path/'liked_posts.html'
    f.write_text('''<div>private message must not appear in output</div>
<div class="_3-94 _a6-o">Dec 11, 2024 3:17 pm</div>
<div class="_3-94 _a6-o">Dec 11, 2024 3:17 pm</div>''')
    dates=extract_timestamps(f, FOOTER)
    assert len(dates)==2
    assert dates[0].year==2024


def test_paired_cycle_only_when_complete():
    rows=[]
    for day in range(1,30):
        rows.append({'cycle_start_date':'2025-07-11', 'cycle_day':str(day), 'instagram_likes':str(9 if day<=5 else 4)})
    vals=pair_by_cycle(rows,'instagram_likes')
    assert len(vals)==1
    assert vals[0]['difference']==5.0
