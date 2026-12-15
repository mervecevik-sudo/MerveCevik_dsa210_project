"""Render only aggregate summaries, without individual dates."""

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
from context_models import K
import matplotlib.pyplot as plt

ink = "#172f44"
sub = "#476071"
teal = "#007c76"
blue = "#3867a4"
red = "#bd5143"
violet = "#775493"
pal = [red, teal, blue, violet]
style = {
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.bottom": False,
    "axes.spines.left": False,
    "xtick.color": sub,
    "ytick.color": sub,
    "text.color": ink,
    "axes.labelcolor": sub,
    "axes.titlecolor": ink,
    "axes.titleweight": "bold",
    "xtick.major.size": 0,
    "ytick.major.size": 0,
}


def head(f, label, title, subtitle):
    f.text(0.046, 0.945, label, color=teal, weight="bold", fontsize=11)
    f.text(0.045, 0.889, title, weight="bold", fontsize=21)
    f.text(0.046, 0.845, subtitle, color=sub, fontsize=12)


def finish(f, name, out):
    f.savefig(out / (name + ".png"), dpi=190, facecolor="white")
    plt.close(f)


def draw(v, tables, out, synthetic):
    with plt.rc_context(style):
        for plot in (interaction, timeline, profiles_plot):
            plot(v, tables, out, synthetic)


def interaction(v, tables, out, synthetic):
    f = plt.figure(figsize=(12.8, 7.4))
    head(
        f,
        "THE INVISIBLE RHYTHMS    /    01      EXPLORATORY"
        + ("    /    SYNTHETIC" if synthetic else ""),
        "Steps and outgoing messages by day type",
        f"{len(v):,} days   •   The difference is the weekend slope minus the weekday slope.",
    )
    a, b = f.subplots(1, 2, gridspec_kw={"width_ratios": [1, 1.1]})
    f.subplots_adjust(left=0.083, right=0.952, bottom=0.24, top=0.676, wspace=0.37)
    a.set_title("Average outgoing messages per day", loc="left", fontsize=13, pad=20)
    try:
        thirds = pd.qcut(v.steps, 3, labels=False)
    except ValueError:
        thirds = pd.qcut(v.steps.rank(method="first"), 3, labels=False)
    avg = pd.crosstab(
        thirds,
        v.wk,
        values=v[K[1]],
        aggfunc="mean",
    ).reindex(index=range(3), columns=[0, 1])
    for j, c in enumerate([teal, violet]):
        bars = a.bar(
            np.arange(3) + 0.18 * (2 * j - 1),
            avg[j],
            width=0.34,
            color=c,
            label=["Weekday", "Weekend"][j],
        )
        a.bar_label(bars, fmt="%.1f", padding=4, fontsize=10)
    a.set_ylim(0, avg.max().max() * 1.4)
    a.set_xticks(range(3), ["Low", "Middle", "High"])
    a.legend(frameon=False, ncol=2, loc="upper left")
    a.set_xlabel("Steps per day, grouped into thirds", labelpad=10)
    a.grid(axis="y", alpha=0.17)
    a.set_axisbelow(True)
    b.set_title("Adjusted slopes and their difference", loc="left", fontsize=13, pad=20)
    b.axvline(0, c=ink, ls="--", lw=1)
    for i, (est, se, lo, hi, p) in enumerate(tables["weekend"].iloc[:3, 3:].values):
        c = [teal, violet, ink][i]
        b.errorbar(
            est,
            2 - i,
            xerr=[[est - lo], [hi - est]],
            fmt="o",
            ms=9,
            capsize=5,
            color=c,
            lw=2,
        )
        b.text(est, 2.17 - i, f"{est:+.3f}", color=c, weight="bold", ha="center")
    b.set_yticks([2, 1, 0], ["Weekday", "Weekend", "Difference"])
    b.set_ylim(-0.48, 2.55)
    b.margins(x=0.17)
    b.set_xlabel("Log–log coefficient  /  95% interval", labelpad=10)
    b.grid(axis="x", alpha=0.15)
    f.text(
        0.047,
        0.085,
        "Bars show raw means by step tertile. Slopes adjust for calendar month and day of week.",
        color=sub,
        fontsize=10,
    )
    f.text(
        0.047,
        0.05,
        "Both counts use log(1 + count). Intervals use Newey–West standard errors with a seven-day lag.",
        color=sub,
        fontsize=10,
    )
    finish(f, "weekend-interaction", out)


def timeline(v, tables, out, synthetic):
    p = tables["periods"]
    months = p[p.scale == "month"]
    q = p[p.scale == "quarter"]
    pooled = p.estimate.iloc[0]
    f = plt.figure(figsize=(13.5, 8.4))
    head(
        f,
        "THE INVISIBLE RHYTHMS    /    02      EXPLORATORY"
        + ("    /    SYNTHETIC" if synthetic else ""),
        "Steps and outgoing messages over time",
        f"{len(v):,} days   •   Each point or bar estimates a separate within-period association.",
    )
    a, b = f.subplots(2, 1, gridspec_kw={"height_ratios": [0.85, 1.5]})
    f.subplots_adjust(left=0.088, right=0.963, bottom=0.20, top=0.735, hspace=0.65)
    a.set_title(
        f"Monthly slopes   /   {len(months)} complete months",
        loc="left",
        fontsize=12,
        pad=9,
    )
    a.bar(
        months.period,
        months.estimate,
        width=0.72,
        color=[teal if w < 0 else "#b76a27" for w in months.estimate],
    )
    b.set_title("Quarterly slopes   /   95% intervals", loc="left", fontsize=12, pad=9)
    b.axhline(pooled, lw=1.3, color=violet, ls="--", label=f"Pooled {pooled:+.3f}")
    b.errorbar(
        np.arange(len(q)),
        q.estimate,
        yerr=[q.estimate - q.low, q.high - q.estimate],
        color=teal,
        fmt="o-",
        ms=7,
        lw=1.7,
        capsize=5,
    )
    b.legend(frameon=False, loc="best")
    for ax, data in [(a, months), (b, q)]:
        ax.axhline(0, lw=0.9, color=ink)
        ticks = np.arange(0, len(data), max(1, int(np.ceil(len(data) / 12))))
        labels = (
            data.period
            if ax is a
            else data.period + "\n" + data.days.astype(str) + " days"
        )
        ax.set_xticks(ticks, labels.iloc[ticks], fontsize=9)
        ax.grid(axis="y", alpha=0.18)
        ax.set_ylabel("Adjusted slope", labelpad=10)
    f.text(
        0.045,
        0.082,
        "Each model uses log(1 + count) for both measures and controls for day of week. Quarterly fits also control for calendar month.",
        fontsize=10.5,
        color=sub,
    )
    f.text(
        0.045,
        0.046,
        "Quarters require at least 60 days. Intervals are pointwise with seven-day HAC errors.",
        fontsize=10.5,
        color=sub,
    )
    finish(f, "steps-time-stability", out)


def profiles_plot(v, tables, out, synthetic):
    from matplotlib.colors import LinearSegmentedColormap

    f = plt.figure(figsize=(13.5, 10))
    head(
        f,
        "THE INVISIBLE RHYTHMS    /    03      EXPLORATORY"
        + ("    /    SYNTHETIC" if synthetic else ""),
        "Daily behavioral profiles by context",
        "Four K-means profiles   •   Top: typical daily counts (medians). Bottom: percentage of days in each group assigned to each profile.",
    )
    a = f.add_axes([0.235, 0.531, 0.72, 0.216])
    b = f.add_axes([0.235, 0.123, 0.72, 0.304])
    a.set_title("A   /   Median counts by profile", loc="left", fontsize=13, pad=37)
    profiles = tables["profiles"]
    shares = tables["shares"]
    med = profiles[K].values
    rel = profiles[["z_" + k for k in K]].values
    cmap = LinearSegmentedColormap.from_list("z", ["#d0b6e1", "#f4f6f7", "#83c6bc"])
    a.imshow(rel, cmap=cmap, aspect="auto", vmin=-1.55, vmax=1.55)
    a.set_xticks(range(4), ["Steps", "Messages", "Likes", "Saves"])
    a.set_yticks(range(4), [f"Profile {x}" for x in "ABCD"])
    for i in range(4):
        for j in range(4):
            a.text(
                j,
                i,
                f"{med[i,j]:,.0f}" if med[i, j] % 1 == 0 else f"{med[i,j]:,.1f}",
                ha="center",
                va="center",
                weight="bold",
                fontsize=13,
            )
    b.set_title("B   /   Share of days by context", loc="left", fontsize=13, pad=36)
    f.text(
        0.235,
        0.495,
        "Purple / teal = below / above average on the standardized log scale. The four features alone determine membership.",
        fontsize=10,
        color=sub,
    )
    v1 = shares[list("ABCD")].values
    b.imshow(
        v1,
        aspect="auto",
        vmin=0,
        vmax=75,
        cmap=LinearSegmentedColormap.from_list("c", ["#f1f6fa", "#97ccc8", "#00585b"]),
    )
    b.set_yticks(
        range(len(shares)),
        [f"{x}   ({y} days)" for x, y in zip(shares.group, shares.days)],
    )
    b.set_xticks(
        range(4), [f"{x}   /   {y} days" for x, y in zip("ABCD", profiles.days)]
    )
    for i in range(len(shares)):
        for j in range(4):
            b.text(
                j,
                i,
                f"{v1[i,j]:.1f}%",
                color="white" if v1[i, j] > 48 else ink,
                ha="center",
                va="center",
                weight="bold",
            )
    for i in (
        [1.5, 4.5]
        if len(shares) > 4 and shares.group.iloc[2].startswith("Cycle")
        else [1.5]
    ):
        b.axhline(i, lw=4, color="white")
    for ax in (a, b):
        ax.xaxis.tick_top()
        ax.tick_params(pad=7, labelsize=10)
        for i in [0.5, 1.5, 2.5]:
            ax.axvline(i, lw=2, color="white")
    f.text(
        0.045,
        0.064,
        "Each row in B sums to about 100%. Cycle rows use the same eligible cycles. Days 1–3 are included in days 1–5.",
        fontsize=10.5,
        color=sub,
    )
    f.text(
        0.045,
        0.034,
        "Year rows require at least 180 days. Profiles summarize recorded actions, not app duration or health states.",
        fontsize=10.5,
        color=sub,
    )
    finish(f, "behavior-profiles", out)
