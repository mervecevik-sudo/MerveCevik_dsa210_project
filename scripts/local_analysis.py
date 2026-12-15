"""Launch a temporary, output-stripped JupyterLab session for daily CSVs."""
import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import nbformat
from tornado.web import HTTPError

from daily_inputs import ROOT, InputError, private_calendars

NAME = 'Private_EDA.ipynb'


def strip_outputs(model, path='', **kwargs):
    """Reject unsafe saves. Jupyter logs ordinary exceptions and continues saving."""
    try:
        if model['type'] != 'notebook':
            if str(path).lower().endswith('.ipynb'):
                raise ValueError('Notebook saved as an ordinary file')
            return
        notebook = model['content']
        _clear_outputs(notebook)
        if notebook.get('metadata') or any(
            cell.get('metadata') or cell.get('attachments') or cell.get('outputs')
            or cell.get('execution_count') is not None for cell in notebook['cells']
        ):
            raise ValueError('Incomplete cleanup')
    except Exception:
        # HTTPError stops the write. Never expose the offending cell or exception.
        raise HTTPError(500, 'Private notebook save rejected: cleanup failed.') from None


def _clear_outputs(notebook):
    notebook['metadata'] = {}
    for cell in notebook['cells']:
        cell['metadata'] = {}
        cell.pop('attachments', None)
        if cell['cell_type'] == 'code':
            cell['outputs'] = []
            cell['execution_count'] = None


def private_notebook():
    """Reuse the reviewed analysis cells without copying the synthetic fixture."""
    public = nbformat.read(ROOT / 'notebooks/01_exploratory_analysis.ipynb', as_version=4)
    cells = {cell.id: cell for cell in public.cells}
    note = nbformat.v4.new_markdown_cell(
        '# The Invisible Rhythms · Private daily analysis\n'
        'Run all cells in order. View results here only. Do not export, copy, or share. '
        'The server clears outputs on save. Close the tab and shut down the server when done.')
    setup = nbformat.v4.new_code_cell("""import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display

sys.path.insert(0, os.environ['DSA210_SCRIPTS'])
from daily_inputs import private_calendars
from instagram_daily_pipeline import pair_by_cycle, FILES, monthly_centered_corr""")
    load = nbformat.v4.new_code_cell("daily, audit, digital = private_calendars(os.environ['DSA210_DAILY'])")
    result = nbformat.v4.new_notebook(cells=[note, setup, cells['eda-labels'], load])
    result.cells.append(nbformat.v4.new_markdown_cell('## Part I — The Invisible Cycle'))
    for number in range(4, 14):
        cell = cells[f'eda-{number}']
        cell.source = cell.source.replace('Synthetic ', 'Private ')
        result.cells.append(cell)
    result.cells.append(nbformat.v4.new_markdown_cell("""## Part II — Scroll or Socialize?

Use shared digital dates without conditioning on cycle timing. A recorded zero counts as an observation.
Statistics use all complete pairs for each comparison. Plots require 25 paired days and hide bins
with fewer than three days for privacy. Color indicates days per visible bin.
Pearson r uses log(1 + count) centered within calendar month, following the existing exploratory method.
A blank r means fewer than 25 paired days or insufficient within-month variation. These repeated days
may be correlated. Logged actions do not measure scrolling time, and one chat covers only selected communication."""))
    result.cells.append(nbformat.v4.new_code_cell("""rows = []
fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout='constrained')
fig.suptitle('Private · WhatsApp and Instagram on shared days')
for ax, col in zip(axes, ['instagram_likes', 'instagram_saves']):
    pair = digital[['date', 'messages_sent', col]].dropna().copy()
    x, y = pair[col], pair.messages_sent
    r = None
    if len(pair):
        month = pair.date.dt.strftime('%Y-%m')
        varies = pair.groupby(month)[[col, 'messages_sent']].nunique().gt(1).any()
        if varies.all():
            pair['date'] = pair.date.dt.strftime('%Y-%m-%d')
            r = monthly_centered_corr(pair.to_dict('records'), col, 'messages_sent')['r']
    image = ax.hexbin(x, y, gridsize=18, mincnt=3, cmap='viridis') if len(pair) >= 25 else None
    if image is None or not image.get_array().size:
        ax.set_axis_off()
        ax.text(.5, .5, labels[col] + ' · Plot hidden for privacy', ha='center', transform=ax.transAxes)
    else:
        fig.colorbar(image, ax=ax, label='Days')
    ax.set(xlabel=labels[col] + ' per day', ylabel='Outgoing messages per day')
    rows.append({'Measure': labels[col], 'Paired days': len(pair),
                 'Missing pairs on shared dates': len(digital) - len(pair),
                 'IG mean': x.mean(), 'IG median': x.median(),
                 'Messages mean': y.mean(), 'Messages median': y.median(),
                 'Within-month r': np.nan if r is None else r})
display(pd.DataFrame(rows).set_index('Measure').round(3))
plt.show()"""))
    strip_outputs({'type': 'notebook', 'content': result})
    nbformat.validate(result)
    return result


def launch(directory):
    from jupyterlab.labapp import LabApp

    # Fail before opening a browser. Only fixed validation messages reach stderr.
    private_calendars(directory)
    with TemporaryDirectory(prefix='dsa210-') as temp:
        session = Path(temp).resolve()
        if any(p == ROOT or (p / '.git').exists() for p in (session, *session.parents)):
            raise InputError('Choose a system temporary directory outside Git.')
        nbformat.write(private_notebook(), session / NAME)
        os.environ['DSA210_DAILY'] = str(Path(directory).expanduser().resolve())
        os.environ['DSA210_SCRIPTS'] = str(ROOT / 'scripts')
        # Use a dedicated server, even if another Lab instance is running.
        server = LabApp.initialize_server(argv=[
            f'--ServerApp.root_dir={session}', '--ServerApp.ip=127.0.0.1',
            '--ServerApp.log_level=ERROR',
        ])
        if Path(server.root_dir).resolve() != session:
            raise InputError('Unable to isolate the temporary notebook.')
        server.default_url = f'/lab/tree/{NAME}'
        server.contents_manager.pre_save_hook = strip_outputs
        server.start()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private-dir', required=True, help='Absolute daily CSV folder outside Git')
    args = parser.parse_args()
    try:
        launch(args.private_dir)
    except InputError as error:
        parser.exit(1, f'{error}\n')
