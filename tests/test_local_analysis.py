"""Only fabricated daily data. No real folders, exports, or running kernels needed."""
import ast
from pathlib import Path
import sys

import nbformat
import pandas as pd
import pytest
from jupyter_server.services.contents.filemanager import FileContentsManager
from tornado.web import HTTPError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from daily_inputs import InputError, SOURCES, private_daily, private_calendars
from local_analysis import private_notebook, strip_outputs


@pytest.fixture
def daily_folder(tmp_path):
    days = pd.date_range('2001-01-01', periods=22)
    health = pd.DataFrame(dict(date=days, steps=range(22), is_partial_day=[0]*21+[1],
                               cycle_start_date='2001-01-01', cycle_day=range(1, 23),
                               period_flow_recorded=[1]*4+[0]*18))
    chat = pd.DataFrame({'date': days[1:], 'messages_sent': range(21)})
    instagram = pd.DataFrame({k: days if k == 'date' else 3
                              for k in sorted(SOURCES['Instagram'][1])}).drop(index=2)
    for (name, _), table in zip(SOURCES.values(), [health, chat, instagram]):
        table.iloc[::-1].to_csv(tmp_path / name, index=False)
    return tmp_path


def test_aligned_and_quiet(daily_folder, capsys):
    df, audit = private_daily(daily_folder)
    assert df.date.is_monotonic_increasing and len(df) == 21
    assert pd.isna(df.partner_messages_sent.iloc[0]) and df.partner_messages_sent.iloc[1] == 0
    assert pd.isna(df.instagram_saves.iloc[2])
    assert audit['Partial days excluded'] == audit['Instagram absent dates'] == 1
    assert audit['WhatsApp rows outside retained dates'] == 1
    assert df.steps.mean() == 10
    assert capsys.readouterr() == ('', '')


@pytest.mark.parametrize('source', SOURCES)
def test_duplicate_dates(daily_folder, source):
    p = daily_folder / SOURCES[source][0]
    p.write_text(p.read_text() + p.read_text().splitlines()[1] + '\n')
    with pytest.raises(InputError, match='duplicate daily date'):
        private_daily(daily_folder)


@pytest.mark.parametrize('col,value', [('steps', '-1'), ('steps', '1.2'), ('steps', 'SECRET'),
                                       ('cycle_day', '99'), ('date', '2001-02-30'),
                                       ('period_flow_recorded', '3'), ('is_partial_day', '')])
def test_invalid_values_redacted(daily_folder, col, value, capsys):
    p = daily_folder / SOURCES['Health'][0]
    df = pd.read_csv(p, dtype=str)
    df.loc[0, col] = value
    df.to_csv(p, index=False)
    with pytest.raises(InputError) as error:
        private_daily(daily_folder)
    assert 'SECRET' not in str(error.value) and str(p) not in str(error.value)
    assert capsys.readouterr() == ('', '')


def test_external_only(daily_folder):
    for folder in [ROOT, ROOT / 'tests', Path('relative')]:
        with pytest.raises(InputError, match='outside Git'):
            private_daily(folder)
    alias = daily_folder / 'alias'
    alias.symlink_to(ROOT / 'tests')
    with pytest.raises(InputError, match='outside Git'):
        private_daily(alias)
    file = daily_folder / SOURCES['Health'][0]
    file.unlink()
    with pytest.raises(InputError, match='regular'):
        private_daily(daily_folder)
    file.symlink_to(ROOT / 'README.md')
    with pytest.raises(InputError, match='regular'):
        private_daily(daily_folder)


def test_schema_and_alignment(daily_folder):
    p = daily_folder / SOURCES['WhatsApp'][0]
    for header in ['date', 'date,messages_sent,messages_sent', 'date,messages_sent,text']:
        p.write_text(header + '\n')
        with pytest.raises(InputError, match='columns'):
            private_daily(daily_folder)
    p.write_text('date,messages_sent\n1999-01-01,4\n')
    with pytest.raises(InputError, match='overlap'):
        private_daily(daily_folder)


def test_clean_save():
    nb = private_notebook()
    nb.cells[1].outputs = [nbformat.v4.new_output('stream', name='stdout', text='SECRET')]
    nb.cells[1].execution_count = 1
    nb.cells[0].attachments = {'plot': {'image/png': 'SECRET'}}
    nb.metadata['widgets'] = {'private': 'SECRET'}
    strip_outputs({'type': 'notebook', 'content': nb})
    assert 'SECRET' not in nbformat.writes(nb)
    assert nb.cells[1].execution_count is None


def test_both_modes(daily_folder, monkeypatch, capsys):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import IPython.display
    monkeypatch.setattr(plt, 'show', lambda: plt.close('all'))
    tables = []
    monkeypatch.setattr(IPython.display, 'display', tables.append)
    monkeypatch.setenv('DSA210_DAILY', str(daily_folder))
    monkeypatch.setenv('DSA210_SCRIPTS', str(ROOT / 'scripts'))
    monkeypatch.chdir(ROOT)
    monkeypatch.setattr(sys, 'path', sys.path.copy())
    public = nbformat.read(ROOT / 'notebooks/01_exploratory_analysis.ipynb', 4)
    for nb, size in [(public, 169), (private_notebook(), 21)]:
        nbformat.validate(nb)
        tables.clear()
        namespace = {}
        for cell in nb.cells:
            assert not cell.get('outputs') and not cell.get('attachments')
            if cell.cell_type == 'code':
                exec(cell.source, namespace)
        assert len(namespace['daily']) == size
        # Only the reviewed summaries should reach display(), never daily rows.
        assert len(tables) == (5 if nb is public else 6)
        if nb is not public:
            assert tables[-1]['Paired days'].eq(19).all()
            assert tables[-1]['Within-month r'].isna().all()
        for table in tables:
            assert isinstance(table, pd.DataFrame)
            assert not {'date', 'cycle_start_date', 'cycle'} & set(table.columns)
            assert not isinstance(table.index, (pd.DatetimeIndex, pd.RangeIndex))
        if nb is not public:
            assert namespace['stats'].loc['steps', 'mean'] == 10
            assert capsys.readouterr() == ('', '')
        else:
            assert 'Synthetic checks passed' in capsys.readouterr().out


def test_missing_timing_and_counts(daily_folder):
    p = daily_folder / SOURCES['Health'][0]
    df = pd.read_csv(p)
    df[['steps', 'cycle_day', 'cycle_start_date']] = ''
    df.to_csv(p, index=False)
    daily, _ = private_daily(daily_folder)
    assert daily.steps.isna().all() and daily.cycle_day.isna().all()
    assert not daily.early_cycle.any() and not daily.mid_cycle_reference.any()
    assert daily.partner_messages_sent.count() == 20


@pytest.mark.parametrize('failure', ['exception', 'incomplete', 'plain_file'])
def test_jupyter_rejects_unsafe_save(tmp_path, monkeypatch, failure):
    # Exercise Jupyter itself. An ordinary exception from a hook would allow a write.
    manager = FileContentsManager(root_dir=str(tmp_path))
    manager.pre_save_hook = strip_outputs
    target = tmp_path / 'Private_EDA.ipynb'
    nb = private_notebook()
    nbformat.write(nb, target)
    original = target.read_bytes()
    nb.cells[1].outputs = [nbformat.v4.new_output('stream', name='stdout', text='SECRET')]
    model = dict(type='notebook', content=nb, format='json')

    def broken_cleanup(notebook):
        if failure == 'exception':
            raise RuntimeError('SECRET')
        # Simulate a cleanup that returns normally but leaves the output intact.

    if failure == 'plain_file':
        model = dict(type='file', format='text', content=nbformat.writes(nb))
    else:
        monkeypatch.setattr('local_analysis._clear_outputs', broken_cleanup)
    with pytest.raises(HTTPError) as error:
        manager.save(model, path=target.name)
    assert error.value.status_code == 500 and 'SECRET' not in str(error.value)
    assert target.read_bytes() == original


def test_private_cells_have_no_exports_or_implicit_row_displays():
    # Regression guard for common mistakes, not a sandbox for arbitrary Python.
    forbidden = {'print', 'open', 'write', 'write_text', 'write_bytes', 'savefig',
                 'save', 'savez', 'savetxt', 'dump', 'to_csv', 'to_json', 'to_excel',
                 'to_parquet', 'to_pickle', 'to_html', 'to_sql', 'to_clipboard'}
    for cell in private_notebook().cells:
        if cell.cell_type != 'code':
            continue
        tree = ast.parse(cell.source)
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                name = getattr(node.func, 'attr', getattr(node.func, 'id', None))
                assert name not in forbidden, f'Review {name} in {cell.id}'
        # IPython also displays a trailing expression such as daily.head().
        if tree.body and isinstance(tree.body[-1], ast.Expr):
            result = tree.body[-1].value
            assert isinstance(result, ast.Call)
            assert ast.unparse(result.func) in {'display', 'plt.show'}


def test_digital_calendar_independent_of_cycle_and_health_coverage(daily_folder):
    path = daily_folder / SOURCES['Health'][0]
    h = pd.read_csv(path)
    h[['cycle_start_date', 'cycle_day']] = ''
    h.iloc[:-3].to_csv(path, index=False)
    daily, audit, digital = private_calendars(daily_folder)
    assert daily.cycle_day.isna().all()
    assert len(digital) == 19
    assert digital.messages_sent.eq(0).any()
    assert not digital.date.isin(h.loc[h.is_partial_day == 1, 'date'].map(pd.Timestamp)).any()
    assert audit['Shared dates on completed Health calendar'] == 18
    assert not {'steps', 'cycle_day', 'cycle_start_date'} & set(digital)


@pytest.mark.parametrize('disjoint', [False, True])
def test_private_digital_statistics(daily_folder, monkeypatch, disjoint):
    import matplotlib.pyplot as plt
    import IPython.display
    dates = pd.date_range('2002-01-01' if disjoint else '2001-01-01', periods=60)
    chat = pd.DataFrame({'date': dates, 'messages_sent': range(60)})
    ig = pd.DataFrame({key: dates if key == 'date' else 0 for key in SOURCES['Instagram'][1]})
    ig['instagram_likes'] = chat.messages_sent
    ig.loc[0, 'instagram_likes'] = None
    chat.to_csv(daily_folder / SOURCES['WhatsApp'][0], index=False)
    ig.to_csv(daily_folder / SOURCES['Instagram'][0], index=False)
    monkeypatch.setenv('DSA210_DAILY', str(daily_folder))
    monkeypatch.setenv('DSA210_SCRIPTS', str(ROOT / 'scripts'))
    monkeypatch.setattr(sys, 'path', sys.path.copy())
    tables = []
    monkeypatch.setattr(IPython.display, 'display', tables.append)
    monkeypatch.setattr(plt, 'show', lambda: plt.close('all'))
    namespace = {}
    for cell in private_notebook().cells:
        if cell.cell_type == 'code':
            exec(cell.source, namespace)
    summary = tables[-1]
    if disjoint:
        assert namespace['audit']['Shared dates on completed Health calendar'] == 0
        assert namespace['daily'].partner_messages_sent.isna().all()
        assert len(namespace['pairs']['steps']) == 1
        assert not namespace['pairs']['instagram_likes'].size
        with pytest.raises(InputError, match='overlap'):
            private_daily(daily_folder)
    assert list(summary['Paired days']) == ([59, 60] if disjoint else [58, 59])
    assert summary.loc['Instagram likes', 'Within-month r'] == 1
    assert pd.isna(summary.loc['Instagram saves', 'Within-month r'])


def test_private_hexbin_thresholds(monkeypatch):
    import matplotlib.pyplot as plt
    import numpy as np
    from instagram_daily_pipeline import monthly_centered_corr

    # 25 pairs for likes, 24 for saves. The two rare days must still affect means.
    counts = [0] * 20 + [3] * 3 + [10] * 2
    digital = pd.DataFrame({'date': pd.date_range('2001-01-01', periods=25),
                            'messages_sent': counts, 'instagram_likes': counts,
                            'instagram_saves': counts[:-1] + [None]})
    labels = {'instagram_likes': 'Likes', 'instagram_saves': 'Saves'}
    tables = []
    monkeypatch.setattr(plt, 'show', lambda: None)
    ns = dict(pd=pd, np=np, plt=plt, digital=digital, labels=labels,
              monthly_centered_corr=monthly_centered_corr, display=tables.append)
    exec(private_notebook().cells[-1].source, ns)
    likes, saves = ns['axes']
    assert sorted(likes.collections[0].get_array()) == [3, 20]
    assert not saves.axison and not saves.collections
    assert tables[0].loc['Likes', 'IG mean'] == round(29 / 25, 3)
    assert tables[0].loc['Likes', 'Within-month r'] == 1
    assert tables[0].loc['Saves', 'Paired days'] == 24
    plt.close(ns['fig'])
