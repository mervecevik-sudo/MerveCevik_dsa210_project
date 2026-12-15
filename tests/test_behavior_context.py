"""Fabricated counts only, including the external CSV integration test."""

from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import behavior_context as bc
from daily_inputs import InputError, SOURCES


def test_known_slopes_and_contrast():
    v = bc.prepare(bc.synthetic())
    v[bc.K[1]] = np.expm1(10 + (-0.5 + 0.25 * v.wk) * np.log1p(v.steps) + v.dow / 10)
    w = bc.weekend(v)
    np.testing.assert_allclose(w.estimate[:3], [-0.5, -0.25, 0.25], atol=1e-8)
    assert {
        "hac14",
        "hac28",
        "raw",
        "cap",
        "curve",
        "ig",
        "binary",
        "omit_2001Q1",
    } <= set(w.model)


def test_calendar_models():
    v = bc.prepare(bc.synthetic())
    periods, changes = bc.temporal(v)
    assert periods.scale.value_counts().to_dict() == dict(
        all=1, year=2, quarter=8, month=24
    )
    assert (
        periods.low.le(periods.estimate).all()
        and periods.high.ge(periods.estimate).all()
    )
    np.testing.assert_allclose(
        changes.estimate[2], changes.estimate[1] - changes.estimate[0]
    )
    partial, _ = bc.temporal(v.iloc[1:])
    assert "2001-01" not in set(partial.period)


def test_gaps_and_duplicates_rejected():
    v = bc.synthetic()
    for bad in [v.drop(index=10), pd.concat([v, v.iloc[:1]])]:
        with pytest.raises(ValueError, match="consecutive"):
            bc.prepare(bad)


def test_stability_and_denominators():
    v = bc.prepare(bc.synthetic(196))
    v.loc[0, "cycle_day"] = np.nan
    a = bc.cluster(v, 3)
    b = bc.cluster(v, 3)
    pd.testing.assert_frame_equal(a["selection"], b["selection"])
    assert a["selection"].k.tolist() == list(range(2, 7))
    assert a["selection"].oob_ari_50.between(-1, 1).all()
    assert a["profiles"].days.sum() == len(v)
    shares = a["shares"]
    assert shares.days.iloc[2:5].tolist() == [30, 78, 18]
    np.testing.assert_allclose(shares[list("ABCD")].sum(axis=1), 100)


def test_external_only(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".git").touch()
    link = tmp_path / "alias"
    link.symlink_to(repo, target_is_directory=True)
    for path in [
        Path("relative"),
        repo / "out",
        link / "out",
        tmp_path,
        tmp_path / "daily" / "out",
    ]:
        with pytest.raises(InputError):
            bc.destination(path, tmp_path / "daily")


def test_external_csv_run(tmp_path, capsys):
    daily = tmp_path / "daily"
    daily.mkdir()
    v = bc.synthetic(210)
    v["messages_sent"] = v[bc.K[1]]
    v["period_flow_recorded"] = 0
    v["is_partial_day"] = 0
    for name, cols in SOURCES.values():
        v.reindex(columns=sorted(cols), fill_value=0).astype(
            {k: int for k in cols if k not in ("date", "cycle_start_date")}
        ).to_csv(daily / name, index=False)
    out = tmp_path / "out"
    bc.run(out, daily, repeats=2)
    assert capsys.readouterr().out == ""
    assert len(list(out.glob("*.csv"))) == 7
    assert len(list(out.glob("*.png"))) == 3
    for path in out.glob("*.csv"):
        assert not {"date", "cycle_day", "cycle_start_date"} & set(pd.read_csv(path))
    assert pd.read_csv(out / "periods.csv").days.iloc[0] == len(v)
    with pytest.raises(InputError):
        bc.run(out, daily, repeats=2)
