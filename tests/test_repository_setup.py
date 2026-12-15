"""Check public repository safeguards without reading any user data."""
from pathlib import Path
import shutil
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_private_paths_ignored(tmp_path):
    if not shutil.which('git'):
        pytest.skip('Git is needed to check ignore rules')
    shutil.copyfile(ROOT / '.gitignore', tmp_path / '.gitignore')
    subprocess.run(['git', 'init', '-q'], cwd=tmp_path, check=True)
    private = ['health.csv', 'exports/messages.CsV', 'anything.csv.gz',
               'data/raw/archive.html', 'data/processed/table.parquet',
               'data/private/events.json', 'outputs/private/chart.png',
               'analysis/exploratory_summary_PRIVATE.json']
    public = ['notebooks/01_exploratory_analysis.ipynb', 'data/README.md']
    result = subprocess.run(
        ['git', '-c', 'core.excludesFile=/dev/null', 'check-ignore', '--stdin'],
        cwd=tmp_path, input='\n'.join(private + public) + '\n',
        text=True, capture_output=True, check=True,
    )
    assert result.stdout.splitlines() == private


def test_notebook_runtime_dependencies():
    from importlib.metadata import version
    from packaging.requirements import Requirement

    requirements = (ROOT / 'requirements.txt').read_text().splitlines()
    packages = {r.name.lower(): r for r in map(Requirement, requirements)
                if r.name.lower() in {'jupyterlab', 'ipykernel'}}
    assert set(packages) == {'jupyterlab', 'ipykernel'}
    for name, requirement in packages.items():
        assert version(name) in requirement.specifier
