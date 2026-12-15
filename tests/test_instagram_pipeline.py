import json
import sys
from datetime import date

import pytest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from instagram_daily_pipeline import extract_timestamps, FOOTER, pair_by_cycle, FILES, main, read_csv_by_date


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


def test_duplicate_daily_key_stops_before_writes(tmp_path):
    health = tmp_path / 'health.csv'
    health.write_text('date,steps\n2030-01-01,100\n2030-01-01,200\n')
    output = tmp_path / 'out'
    with pytest.raises(ValueError, match='Duplicate daily date'):
        main(tmp_path, health, output, date(2030, 1, 2))
    assert not output.exists()


@pytest.mark.parametrize('key', ['', '2030-02-30', '20300101'])
def test_invalid_daily_keys(tmp_path, key):
    daily = tmp_path / 'daily.csv'
    daily.write_text(f'date,steps\n{key},100\n')
    with pytest.raises(ValueError, match='YYYY-MM-DD'):
        read_csv_by_date(daily)


def test_cutoff_includes_last_complete_day_and_limits_metadata(tmp_path):
    for filename, _ in FILES.values():
        (tmp_path / filename).write_text('')
    (tmp_path / 'liked_posts.html').write_text(''.join(
        f'<div class="_3-94 _a6-o">Jan {day:02d}, 2030 3:17 pm</div>'
        for day in [1, 3, 3, 4]
    ))
    health = tmp_path / 'health.csv'
    health.write_text('date,is_partial_day,partner_messages_sent,steps\n'
                      '2030-01-01,0,0,100\n2030-01-02,1,2,150\n'
                      '2030-01-03,0,3,200\n2030-01-04,0,5,250\n')
    output = tmp_path / 'out'
    with pytest.raises(ValueError, match='No Instagram events'):
        main(tmp_path, health, output, date(2029, 12, 31))
    assert not output.exists()
    main(tmp_path, health, output, date(2030, 1, 3))
    daily = read_csv_by_date(output / 'instagram_daily_PRIVATE.csv')
    assert [r['instagram_likes'] for r in daily.values()] == ['1', '0', '2']
    merged = read_csv_by_date(output / 'integrated_daily_PRIVATE.csv')
    assert list(merged) == ['2030-01-01', '2030-01-03']
    summary = json.loads((output / 'exploratory_summary_PRIVATE.json').read_text())
    assert summary['analysis_end_date'] == '2030-01-03'
    assert summary['instagram_metadata']['instagram_likes']['count_2030'] == 3
    assert summary['by_year']['2030']['liked_events'] == 3
    assert summary['paired_tests']['steps']['fdr_bh_q'] is None
