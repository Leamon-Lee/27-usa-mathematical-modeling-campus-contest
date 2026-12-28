"""Make the report graphics from the model and the contest data. No manual tracing."""

from math import isclose

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon, Rectangle
from solve import ROOT, V, cases, conditions, patterns, pumps, rain, solve

OUT = ROOT / "report" / "figures"
PNG = ROOT / "results" / "figures"
OUT.mkdir(exist_ok=True, parents=True)
PNG.mkdir(exist_ok=True, parents=True)
ink, muted, rule = "#202328", "#42474B", "#dce1e3"
navy, red = "#254461", "#AB3445"
mint, sky = "#ECECEC", "#EBEBEB"
blue, amber, teal = "#153C79", "#953E22", "#262626"
storms = [blue, amber, teal]
threshold = "#42474B"
width = 8.0
plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "legend.fontsize": 10,
        "font.size": 10.5,
        "text.color": ink,
        "axes.labelcolor": muted,
        "axes.titleweight": "bold",
        "axes.titlecolor": ink,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.axisbelow": True,
        "xtick.color": muted,
        "ytick.color": muted,
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "lines.solid_capstyle": "round",
        "lines.linewidth": 2.0,
        "pdf.fonttype": 42,
        "path.simplify": False,
        "axes.unicode_minus": True,
    }
)


def canvas(height):
    return plt.figure(figsize=(width, height), facecolor="white")


def save(fig, name):
    fig.savefig(OUT / (name + ".pdf"), metadata={"CreationDate": None})
    fig.savefig(PNG / (name + ".png"), dpi=320)
    plt.close(fig)


def label(fig, x, y, s, color=ink, size=10, align="left", weight="normal"):
    fig.text(x, y, s, va="center", ha=align, color=color, fontsize=size, weight=weight)


def rule_at(fig, y):
    fig.add_artist(
        Line2D([0.006, 0.994], [y, y], transform=fig.transFigure, color=rule, lw=0.85)
    )


def limit(ax, y):
    ax.axhline(y, color=threshold, ls=(0, (4, 2.8)), lw=1.25, zorder=2.2)


def horizontal(ax):
    ax.spines[["left", "bottom"]].set_visible(True)
    ax.tick_params(length=3, direction="out")
    ax.grid(axis="y", color="#dddddd", lw=0.45)
    ax.margins(x=0)


def overview():
    fig = canvas(3.05)
    # The numeric columns share row centers with the paired point plot.
    bottom, height = 0.15, 0.675
    ax = fig.add_axes([0.251, bottom, 0.46, height])
    ax.set(
        xlim=(50, 330),
        ylim=(-0.5, 4.5),
        yticks=[],
        xticks=[50, 100, 150, 200, 250, 300],
    )
    ax.axvspan(50, 150, color=mint, lw=0)
    ax.grid(axis="x", color=rule, lw=0.7)
    ax.axvline(150, color=threshold, lw=1.25, ls=(0, (4, 2)))
    ax.get_xticklabels()[2].set_color(red)
    label(fig, 0.008, 0.925, "Condition", weight="bold")
    label(fig, 0.252, 0.925, "Worst peak (mm)", weight="bold")
    label(fig, 0.658, 0.925, "150 mm limit", threshold, 9.5, "right")
    rule_at(fig, 0.852)
    for x, model, col, mark in [
        (0.835, "Pump II", navy, "s"),
        (0.99, "Pump V", teal, "o"),
    ]:
        label(fig, x, 0.925, model, col, 10, "right", "bold")
        fig.add_artist(
            Line2D(
                [x - 0.111],
                [0.925],
                transform=fig.transFigure,
                marker=mark,
                ms=7,
                color=col,
                lw=0,
            )
        )
    for c, name in enumerate(
        [
            "Baseline",
            "Rainfall +20%",
            "Runoff C = 0.90",
            "Drainage β = 0.70",
            "Combined",
        ]
    ):
        j = 4 - c
        y = bottom + height * (j + 0.5) / 5
        label(fig, 0.008, y, name, ink, 10, weight="bold" if c == 4 else "normal")
        left, right = [
            1000 * max(solve(a, p, c, k)[0] for k in range(3))
            for a, p in [(50, 5), (77, 2)]
        ]
        ax.plot([left, right], [j, j], lw=2.7, color="#9cb2c1", zorder=2)
        for v, mark, col, x in [(right, "s", navy, 0.835), (left, "o", teal, 0.99)]:
            ax.plot(v, j, marker=mark, mec="white", mew=1, ms=9, color=col, zorder=4)
            label(
                fig, x, y, f"{v:.3f}", col, 10, "right", "bold" if c == 4 else "normal"
            )
    save(fig, "overview")


def section():
    fig = canvas(1.42)
    ax = fig.add_axes([0.005, 0.02, 0.99, 0.96], xlim=(-4.7, 28.4), ylim=(-0.34, 1.14))
    ax.axis("off")
    # Cross-section through the short side. Only the vertical scale is exaggerated.
    h = 0.43
    profile = [(-1.1, 0.8), (0, 0.8), (4, 0), (24, 0), (28, 0.8), (28.4, 0.8)]
    ax.add_patch(
        Polygon([*profile, (28.4, -0.08), (-1.1, -0.08)], fc="#d9e3e9", ec="none")
    )
    ax.add_patch(
        Polygon(
            [(4 - 5 * h, h), (4, 0), (24, 0), (24 + 5 * h, h)], fc="#bce8e6", ec="none"
        )
    )
    ax.plot(*zip(*profile), lw=1.65, color=ink)
    ax.plot([4 - 5 * h, 24 + 5 * h], [h, h], lw=1.6, color=teal)

    def dimension(start, end, text, pos, shade="white", color=ink):
        ax.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops={
                "arrowstyle": "<->",
                "lw": 1.0,
                "color": color,
                "shrinkA": 0,
                "shrinkB": 0,
            },
        )
        ax.text(
            *pos,
            text,
            ha="center",
            va="center",
            fontsize=10,
            color=color,
            bbox={"fc": shade, "ec": "none", "pad": 1.6},
        )

    for x in (4, 24):
        ax.plot([x, x], [0, -0.29], lw=0.85, color=muted)
    for y in (0, 0.8):
        ax.plot([-2.4, -1.1], [y, y], lw=0.8, color=muted)
    for x in (4 - 5 * h, 24 + 5 * h):
        ax.plot([x, x], [h, 0.83], ls=":", color=muted, lw=0.9)
    dimension((4, -0.22), (24, -0.22), "20 m", (14, -0.22))
    dimension((-2.25, 0), (-2.25, 0.8), "0.80 m", (-2.25, 0.40))
    dimension(
        (4 - 5 * h, 0.76),
        (24 + 5 * h, 0.76),
        "Water width   20 + 10h   (m)",
        (14, 0.76),
    )
    dimension((19, 0), (19, h), "h", (19.85, h / 2), "#bce8e6", teal)
    ax.text(
        11.8,
        h / 2,
        "Stored water",
        ha="center",
        va="center",
        color="#05575c",
        weight="bold",
    )
    ax.text(
        28.2,
        1,
        "1 vertical : 5 horizontal",
        ha="right",
        va="center",
        color=muted,
        fontsize=9.6,
    )
    ax.text(
        -4.55,
        1,
        "Section across the short side",
        ha="left",
        va="center",
        weight="bold",
        fontsize=10,
    )
    save(fig, "section")


def hydrographs(existing):
    end = 240 if existing else 120
    fig, axes = plt.subplots(
        2, 3, sharex="col", sharey="row",
        figsize=(8, 3.65 if existing else 3.23),
        gridspec_kw={"height_ratios": [1, 3] if existing else [4, 1]},
    )
    fig.subplots_adjust(left=.095, right=.974, bottom=.205, top=.79,
                        wspace=.16, hspace=.16)
    for j, name in enumerate(patterns):
        events = []
        peak, first, _, _, series, runtime = solve(
            25 if existing else 77, 0 if existing else 2, 0, j,
            step=6, full=True, events=events,
        )
        t, h = np.array(series).T
        h *= 1000
        assert isclose(h.max(), 1000 * peak, abs_tol=1e-6)
        assert isclose(t[h.argmax()], first, abs_tol=1e-6)
        top, bottom = axes[:, j]
        ax = bottom if existing else top
        for panel in (top, bottom):
            horizontal(panel)
            panel.set_xlim(0, end)
            panel.set_xticks(np.linspace(0, end, 5))
        top.set_title(f"{chr(97+j)}   {name}", loc="left", fontsize=10)
        top.set_title(f"{1000*peak:.3f} mm", loc="right", fontsize=9.5, fontweight="normal")
        ax.plot(t, h, color=blue, lw=1.45)
        ax.plot(first, peak*1000, "o", color=ink, ms=5, zorder=5)
        limit(ax, 150)
        if not j:
            ax.set_ylabel("Depth (mm)")
        if existing:
            top.bar([r[0] for r in rain], [r[2+j] for r in rain],
                    width=10, align="edge", color="0.4", edgecolor="white", lw=.35)
            top.set(ylim=(0, 155), yticks=[0, 140])
            if not j:
                top.set_ylabel("mm/h", fontsize=9)
            ax.set(ylim=(0, 540), yticks=[0, 150, 300, 450])
            ax.plot(120, np.interp(120, t, h), "o", mfc="white", mec=ink, ms=5, zorder=5)
        else:
            ax.set(ylim=(0, 170), yticks=[0, 20, 60, 100, 150])
            for level in (20, 60):
                ax.axhline(level, ls=":", lw=.9, color="0.35")
            starts = [x for x, e in events if e == "start"]
            stops = [x for x, e in events if e == "stop"]
            assert len(starts) == len(stops)
            assert isclose(sum(b-a for a,b in zip(starts,stops)), runtime)
            edges = [0]
            for a, b in zip(starts, stops):
                assert edges[-1] < a < b <= end
                edges.extend([a, b])
            bottom.step(edges+[end], [0]+[1,0]*len(starts)+[0],
                        where="post", color=amber, lw=1.4)
            bottom.set(ylim=(-.25, 1.25), yticks=[0,1], yticklabels=["OFF","ON"])
            bottom.tick_params(axis="y", labelleft=True, labelsize=8, length=0)
            if not j:
                bottom.set_ylabel("Pump", fontsize=9, labelpad=2)
    keys = [Line2D([], [], color=ink, marker="o", ms=5, ls="", label="First peak"),
            Line2D([], [], color=ink, ls="--", lw=1, label="150 mm limit")]
    if existing:
        keys.append(Line2D([], [], color=ink, marker="o", mfc="white", ms=5,
                           ls="", label="Depth at 120 min"))
    else:
        keys.append(Line2D([], [], color=ink, ls=":", lw=1, label="Start 60 / stop 20 mm"))
    fig.legend(handles=keys, loc="upper center", ncol=3, frameon=False, fontsize=9.5)
    fig.supxlabel("Time since rain began (min)", fontsize=10, y=.018)
    save(fig, "existing" if existing else "baseline")


def burst():
    fig = canvas(1.95)
    _, m, C, beta = conditions[-1]
    supply = 600 * m * C * max(r[2] for r in rain) / 360
    levels = [supply, supply - 600 * pumps[2][1]]
    levels.extend(
        [levels[-1] - 600 * beta * 0.08, levels[-1] - 600 * beta * 0.08 - V(0.15)]
    )
    assert np.allclose(levels, [252, 180, 146.4, 19.5375])
    ax = fig.add_axes([0.092, 0.205, 0.897, 0.78], ylim=(0, 295), xlim=(-0.6, 4.6))
    ax.set(
        xticks=range(5),
        xticklabels=["Inflow", "Pump II", "Gravity", "Safe storage", "Shortfall"],
        yticks=[0, 100, 200],
        ylabel="Volume (m³)",
    )
    horizontal(ax)
    for i, (lo, hi) in enumerate(zip([0, *levels[1:], 0], [supply, *levels])):
        ax.bar(
            i, hi - lo, bottom=lo, width=0.66, color=[navy, blue, blue, teal, red][i]
        )
        if i < 4:
            ax.plot([i + 0.33, i + 0.67], [levels[i]] * 2, color=muted, lw=1, ls=":")
        txt = ("−" if 0 < i < 4 else "") + f"{hi-lo:.{4 if i>=3 else 1}f}"
        ax.text(
            i,
            hi + 8,
            txt,
            ha="center",
            color=red if i == 4 else ink,
            weight="bold",
            fontsize=10.5,
        )
    save(fig, "burst")


def envelope():
    fig = canvas(3.15)
    x = np.arange(25, 101)
    peaks = np.array([[solve(a, 5, *case)[0] * 1000 for case in cases] for a in x])
    worst = peaks.max(axis=1)
    assert np.all(peaks.argmax(axis=1) == np.where(x <= 70, 13, 14))
    for i, (left, w, xlim, ylim) in enumerate(
        [(0.092, 0.495, (23, 102), (134, 167)), (0.68, 0.3, (73.5, 78.5), (146, 154))]
    ):
        ax = fig.add_axes([left, 0.225, w, 0.62], xlim=xlim, ylim=ylim)
        horizontal(ax)
        limit(ax, 150)
        ax.set_xticks([25, 40, 50, 60, 70, 80, 100] if not i else range(74, 79))
        label(fig, left - 0.045, 0.94, chr(97 + i), ink, 13, weight="bold")
        label(
            fig,
            left,
            0.94,
            "All openings" if not i else "Near the limit",
            ink,
            11,
            weight="bold",
        )
        if not i:
            ax.set_ylabel("Peak depth (mm)")
            ax.axvspan(74, 78, color=sky, zorder=-2)
            for a, txt, xy in [
                (50, "Least cost", (29, 143)),
                (70, "Minimum", (47, 136)),
            ]:
                ax.annotate(
                    txt,
                    (a, worst[a - 25]),
                    xy,
                    fontsize=10,
                    arrowprops=dict(arrowstyle="-", color=ink),
                )
        for mask, c, mark in [(x <= 70, amber, "o"), (x > 70, teal, "D")]:
            ax.scatter(
                x[mask],
                worst[mask],
                s=15 if not i else 38,
                marker=mark,
                c=c,
                lw=0,
                zorder=3,
            )
        if i:
            for a in range(74, 79):
                h = worst[a - 25]
                ax.text(
                    a,
                    h + (0.48 if h > 150 else -0.78),
                    f"{h:.2f}",
                    fontsize=8.6,
                    ha="center",
                    color=red if h > 150 else ink,
                )
    label(
        fig, 0.52, 0.056, "Effective opening area  ($10^{-3}$ m²)", ink, 10.5, "center"
    )
    save(fig, "envelope")


def timing():
    fig = canvas(3.45)
    for i, (left, w, xlim, ylim) in enumerate(
        [(0.09, 0.436, (64, 70.12), (15, 68)), (0.635, 0.34, (78, 80.06), (126, 157))]
    ):
        ax = fig.add_axes([left, 0.195, w, 0.505], xlim=xlim, ylim=ylim)
        horizontal(ax)
        label(fig, left - 0.05, 0.95, chr(97 + i), ink, 13, weight="bold")
        label(
            fig,
            left,
            0.95,
            (
                "Area       Restart        At 70 min"
                if not i
                else "Area        Peak at 80 min"
            ),
            ink,
            11,
            weight="bold",
        )
        ax.set_xticks([64, 66, 68, 70] if not i else [78, 79, 80])
        if i:
            limit(ax, 150)
        else:
            ax.set_ylabel("Depth (mm)")
        for j, (n, col, ls, m) in enumerate(
            [(74, blue, "-", "o"), (76, amber, "--", "s")]
        ):
            events = []
            peak, first, _, _, series, _ = solve(
                n, 5, 4, 2, step=2, full=True, events=events
            )
            t, h = np.array(series).T
            restart = max(x for x, e in events if e == "start" and x < 70)
            onset = np.interp(70, t, h) * 1000
            assert isclose(first, 80)
            ax.plot(t, h * 1000, ls, color=col, lw=1.9)
            ax.plot(
                first if i else restart, peak * 1000 if i else 60, m, color=col, ms=5, mfc=col if i else "white", zorder=5, clip_on=False
            )
            fig.add_artist(
                Line2D(
                    [left - 0.033, left - 0.012],
                    [0.862 - 0.075 * j] * 2,
                    transform=fig.transFigure,
                    color=col,
                    ls=ls,
                    marker=m,
                    mfc=col if i else "white",
                    markevery=[0],
                    ms=4,
                    lw=1.4,
                )
            )
            if not i:
                label(
                    fig,
                    0.09,
                    0.862 - 0.075 * j,
                    f"{n/1000:.3f} m²    {restart:.3f} min    {onset:.3f} mm",
                    col,
                    10.4,
                    weight="bold",
                )

            else:
                label(
                    fig,
                    0.635,
                    0.862 - 0.075 * j,
                    f"{n/1000:.3f} m²    {peak*1000:.3f} mm",
                    col,
                    10.4,
                    weight="bold",
                )
    label(fig, 0.52, 0.055, "Time since rain began (min)", ink, 10.5, "center")
    save(fig, "timing")


if __name__ == "__main__":
    overview()
    section()
    hydrographs(True)
    hydrographs(False)
    burst()
    envelope()
    timing()
