"""Calendar-adjusted steps and outgoing message models."""

import numpy as np
import pandas as pd
import statsmodels.api as sm

K = ["steps", "partner_messages_sent", "instagram_likes", "instagram_saves"]

STATS = ["estimate", "se", "low", "high", "p"]


def prepare(d):
    """Use the same consecutive complete days for all analyses."""
    v = d.dropna(subset=K).sort_values("date").reset_index(drop=True).copy()
    if len(v) < 90 or not v.date.diff().dt.days.dropna().eq(1).all():
        raise ValueError(
            "Need at least 90 consecutive complete days without gaps or duplicates."
        )
    if (
        v[K].nunique().min() < 2
        or (v[K] < 0).any().any()
        or not np.isfinite(v[K]).all().all()
    ):
        raise ValueError("Expected varying finite nonnegative counts.")
    v["dow"] = v.date.dt.dayofweek
    v["wk"] = v.dow.ge(5).astype(int)
    v["mo"] = v.date.dt.to_period("M").astype(str)
    v["yr"] = v.date.dt.year
    v["q"] = v.date.dt.to_period("Q").astype(str)
    return v


def design(z, by=None, mode=""):
    a = z[K].copy()
    if mode == "cap":
        a = a.clip(a.quantile(0.01), a.quantile(0.99), axis=1)
    x = np.log1p(a.steps)
    y = np.log1p(a[K[1]])
    if mode == "raw":
        x = a.steps / 1e3
        y = a[K[1]]
    x = x - x.mean()
    X = pd.DataFrame({"x": x})
    if by is not None:
        X["int"] = x * by.loc[z.index]
    if mode == "ig":
        X["like"] = np.log1p(a[K[2]])
        X["save"] = np.log1p(a[K[3]])
    if mode == "curve":
        X["xx"] = x * x
    fe = ["mo", "dow"] if mode != "binary" else ["mo", "wk"]
    X = X.join(pd.get_dummies(z[fe].astype(str), drop_first=True, dtype=float))
    return sm.add_constant(X), y


def fit(z, by=None, mode="", lag=7):
    X, y = design(z, by, mode)
    if np.linalg.matrix_rank(X) != X.shape[1]:
        raise ValueError("Unidentified regression.")
    return sm.OLS(y, X).fit(
        cov_type="HAC", cov_kwds={"maxlags": lag, "use_correction": True}, use_t=True
    )


def tst(m, hyp):
    r = m.t_test(hyp + "=0")
    return np.array([r.effect.item(), r.sd.item(), *r.conf_int()[0], r.pvalue.item()])


def contrasts(z, by, mode="", lag=7):
    model = fit(z, by, mode, lag)
    return [tst(model, h) for h in ["x", "x+int", "int"]]


def weekend(v):
    """The weekday indicators absorb the weekend main effect."""
    rows = []

    def add(name, z, mode="", lag=7):
        for term, values in zip(
            ["weekday", "weekend", "difference"], contrasts(z, z.wk, mode, lag)
        ):
            rows.append([name, term, len(z), *values])

    for lag in (7, 14, 28):
        add(f"hac{lag}", v, lag=lag)
    for mode in ("binary", "cap", "raw", "ig", "curve"):
        add(mode, v, mode)
    long = v[v.groupby("yr").date.transform("size") >= 180]
    if len(long):
        add("long_years", long)
    for q in v.q.unique():
        subset = v[v.q != q]
        if len(subset) >= 90:
            add("omit_" + q, subset)
    return pd.DataFrame(rows, columns=["model", "term", "days", *STATS])


def temporal(v):
    """Separate period fits and a pooled interaction for each consecutive year pair."""
    rows = []

    def add(scale, period, z):
        if z[K[:2]].nunique().min() < 2:
            return
        raw = z.steps.corr(z[K[1]])
        logged = np.log1p(z.steps).corr(np.log1p(z[K[1]]))
        rows.append([scale, str(period), len(z), raw, logged, *tst(fit(z), "x")])

    add("all", "pooled", v)
    years = []
    for yr, z in v.groupby("yr"):
        if len(z) >= 180:
            years.append(yr)
            add("year", yr, z)
    for q, z in v.groupby("q"):
        if len(z) >= 60:
            add("quarter", q, z)
    for m, z in v.groupby("mo"):
        if len(z) == z.date.dt.days_in_month.iloc[0]:
            add("month", m, z)
    changes = []
    for first, last in zip(years, years[1:]):
        if last == first + 1:
            z = v[v.yr.isin([first, last])]
            for term, values in zip(
                ["first", "last", "difference"], contrasts(z, z.yr.eq(last))
            ):
                changes.append([first, last, term, len(z), *values])
    return (
        pd.DataFrame(
            rows, columns=["scale", "period", "days", "pearson", "log_pearson", *STATS]
        ),
        pd.DataFrame(
            changes, columns=["first_year", "last_year", "term", "days", *STATS]
        ),
    )
