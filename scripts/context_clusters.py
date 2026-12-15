"""Daily profiles and circular block stability diagnostics."""

import numpy as np
import pandas as pd
from context_models import K
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score, adjusted_rand_score as ari
from threadpoolctl import threadpool_limits


def km(X, k):
    return KMeans(n_clusters=k, n_init=50, random_state=210).fit_predict(X)


def stability(L, ref, k, B):
    n = len(L)
    rng = np.random.default_rng(210)
    scores = []
    for i in range(B):
        idx = ((rng.integers(n, size=((n + 13) // 14, 1)) + np.arange(14)) % n).ravel()[
            :n
        ]
        scaler = StandardScaler().fit(L[idx])
        mod = KMeans(n_clusters=k, n_init=10, random_state=100 + i).fit(
            scaler.transform(L[idx])
        )
        label = mod.predict(scaler.transform(L))
        oob = np.setdiff1d(np.arange(n), idx)
        scores.append(
            [ari(ref, label), ari(ref[oob], label[oob]) if len(oob) > 1 else np.nan]
        )
    return np.array(scores)


def contexts(v):
    """Cycle rows share a denominator of cycles with both complete windows."""
    groups = {"Weekdays": v[v.wk == 0], "Weekends": v[v.wk == 1]}
    if {"cycle_day", "cycle_start_date"} <= set(v):
        early = v.cycle_day.between(1, 5)
        ref = v.cycle_day.between(8, 20)
        paired = early.groupby(v.cycle_start_date).transform("sum").eq(5) & ref.groupby(
            v.cycle_start_date
        ).transform("sum").eq(13)
        if paired.any():
            groups.update(
                {
                    "Cycle days 1–5": v[paired & early],
                    "Cycle days 8–20": v[paired & ref],
                    "Cycle days 1–3": v[paired & v.cycle_day.between(1, 3)],
                }
            )
    groups.update({str(y): z for y, z in v.groupby("yr") if len(z) >= 180})
    rows = []
    for name, z in groups.items():
        counts = z.label.value_counts().reindex(list("ABCD"), fill_value=0)
        rows.append([name, len(z), *(100 * counts / len(z))])
    return pd.DataFrame(rows, columns=["group", "days", *"ABCD"])


def cluster(v, repeats=100):
    with threadpool_limits(limits=1):
        return profiles(v.copy(), repeats)


def profiles(v, repeats):
    L = np.log1p(v[K].values)
    Z = StandardScaler().fit_transform(L)
    if len(np.unique(Z, axis=0)) <= 6:
        raise ValueError("Insufficient distinct profiles.")
    grid = []
    for k in range(2, 7):
        labels = km(Z, k)
        scores = stability(L, labels, k, repeats)
        grid.append(
            [
                k,
                silhouette_score(Z, labels),
                *np.nanquantile(scores, [0.1, 0.5, 0.9], axis=0).T.ravel(),
            ]
        )
    selection = pd.DataFrame(
        grid,
        columns=[
            "k",
            "silhouette",
            *[f"{sample}_ari_{q}" for sample in ("all", "oob") for q in (10, 50, 90)],
        ],
    )
    # Freeze the earlier exploratory choice for comparability across reruns.
    labels = km(Z, 4)
    order = v.groupby(labels).steps.median().sort_values().index
    v["label"] = np.array(list("ABCD"))[np.argsort(order.to_numpy())[labels]]
    by = v.groupby("label")
    centers = pd.DataFrame(Z, columns=K).groupby(v.label).mean()
    summary = pd.concat(
        [
            by.size().rename("days"),
            by[K].median(),
            by[K].mean().add_prefix("mean_"),
            centers.add_prefix("z_"),
        ],
        axis=1,
    ).reset_index()
    capped = np.clip(L, *np.quantile(L, [0.01, 0.99], axis=0))
    centered = L - pd.DataFrame(L).groupby(v.mo).transform("mean").values
    checks = pd.DataFrame(
        {
            "variant": ["capped", "month_centered"],
            "ari": [
                ari(labels, km(StandardScaler().fit_transform(a), 4))
                for a in (capped, centered)
            ],
        }
    )
    return dict(
        selection=selection, profiles=summary, shares=contexts(v), sensitivity=checks
    )
