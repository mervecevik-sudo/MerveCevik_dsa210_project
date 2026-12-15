"""Run the three exploratory analyses. Synthetic input unless explicitly requested."""

import argparse
import os
from pathlib import Path
import tempfile
import warnings
import numpy as np
import pandas as pd

from daily_inputs import private_daily, ROOT, InputError
from context_models import prepare, weekend, temporal, K
from context_clusters import cluster


def synthetic(n=730):
    rng = np.random.default_rng(210)
    dates = pd.date_range("2001-01-01", periods=n)
    x = rng.normal(size=n)
    counts = [
        np.exp(9 + 0.55 * x),
        np.exp(4 - 0.3 * x + rng.normal(size=n)),
        rng.poisson(10, n),
        rng.poisson(2, n),
    ]
    v = pd.DataFrame({key: np.rint(a) for key, a in zip(K, counts)})
    v["date"] = dates
    v["cycle_day"] = np.arange(n) % 28 + 1
    v["cycle_start_date"] = dates - pd.to_timedelta(v.cycle_day - 1, unit="D")
    return v


def destination(path, source=None):
    path = Path(path).expanduser()
    if not path.is_absolute() or path.is_symlink():
        raise InputError("Use a new absolute output path.")
    out = path.resolve()
    if (
        out.exists()
        or not out.parent.is_dir()
        or any(p == ROOT or (p / ".git").exists() for p in out.parents)
    ):
        raise InputError("Choose a new folder under an existing directory outside Git.")
    if source and Path(source).expanduser().resolve() in out.parents:
        raise InputError("Separate inputs from outputs.")
    return out


def run(output, source=None, repeats=100):
    out = destination(output, source)
    v = prepare(private_daily(source)[0] if source is not None else synthetic())
    periods, changes = temporal(v)
    tables = dict(
        weekend=weekend(v), periods=periods, year_changes=changes, **cluster(v, repeats)
    )
    from context_figures import draw

    out.mkdir(mode=0o700)
    for name, table in tables.items():
        table.to_csv(out / (name + ".csv"), index=False)
    draw(v, tables, out, source is None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument(
        "--private-dir", help="External directory of validated daily CSVs"
    )
    args = parser.parse_args()
    os.umask(0o077)
    try:
        with tempfile.TemporaryDirectory() as cache, warnings.catch_warnings():
            os.environ["MPLCONFIGDIR"] = cache
            os.environ["XDG_CACHE_HOME"] = cache
            warnings.simplefilter("ignore", category=RuntimeWarning)
            run(args.output_dir, args.private_dir)
    except InputError as error:
        parser.exit(1, str(error) + "\n")
    except Exception:
        parser.exit(
            1,
            "Analysis failed. Check permissions, count variation and at least 90 consecutive complete days. Discard any partial output.\n",
        )
    print(
        ("Private" if args.private_dir else "Synthetic")
        + " aggregate analysis complete."
    )


if __name__ == "__main__":
    main()
