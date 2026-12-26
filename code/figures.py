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
ink, muted, rule = "#122f46", "#496478", "#d4e1e7"
navy, teal, blue, amber, red = "#2b4e77", "#007b70", "#4156ad", "#b95413", "#ac3540"
mint, sky = "#e7f5f1", "#eaf1f8"
blue, amber, teal = "#0067A5", "#BA5600", "#007769"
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
    ax.grid(axis="y", color=rule, lw=0.75)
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
    fig = canvas(3.65 if existing else 2.92)
    stop, top = (240, 525) if existing else (120, 171)
    a, p = (25, 0) if existing else (77, 2)
    for j, col in enumerate(storms):
        left = 0.084 + j * 0.31
        w = 0.266
        # Use the same time scale for rainfall, water and the state strip.
        events = []
        peak, first, duration, _, series, runtime = solve(
            a, p, 0, j, step=6, full=True, events=events
        )
        x, y = np.array(series).T
        y *= 1000
        label(fig, left, 0.948, f"({chr(97+j)}) {patterns[j]}", col, 11.3, "left", "bold")
        label(fig, left + w, 0.948, f"{1000 * peak:.3f} mm", ink, 9.7, "right")
        if existing:
            sub = fig.add_axes([left, 0.731, w, 0.126], xlim=(0, stop), ylim=(0, 148))
            sub.set(yticks=[0, 140] if not j else [], xticks=[])
            sub.bar(
                [row[0] for row in rain],
                [row[j + 2] for row in rain],
                width=9.25,
                align="edge",
                color=col,
            )
            sub.axhline(0, color=rule, lw=1.5)
            if not j:
                sub.set_ylabel("mm/h", fontsize=9, labelpad=2)
            burst = max(rain, key=lambda row: row[j + 2])
            sub.text(
                158,
                70,
                f"Peak rain\n{burst[0]}–{burst[1]} min",
                va="center",
                color=muted,
                fontsize=8.8,
                ha="center",
            )
        base = 0.272 if existing else 0.32
        ax = fig.add_axes([left, base, w, 0.417 if existing else 0.52])
        horizontal(ax)
        ax.set(
            xlim=(0, stop),
            ylim=(0, top),
            xticks=[],
            yticks=[0, 150, 300, 450] if existing else [0, 20, 60, 100, 150],
        )
        if j:
            ax.tick_params(labelleft=False)
        else:
            ax.set_ylabel("Depth (mm)", labelpad=2, fontsize=9.8)
        if existing:
            ax.fill_between(
                x,
                150,
                y,
                where=(y >= 150),
                color=col,
                alpha=0.135,
                interpolate=True,
                lw=0,
            )
            ax.axvline(120, color=muted, ls=(0, (2, 2)), lw=1)
            ax.plot(
                120,
                y[np.flatnonzero(x == 120)[0]],
                marker="o",
                ms=5,
                mfc="white",
                mec=col,
                mew=1.4,
                zorder=4,
            )
        else:
            ax.axhspan(20, 60, color="#eaf1f5", lw=0, zorder=-2)
        limit(ax, 150)
        ax.plot(x, y, color=col, lw=2.05, zorder=3)
        ax.plot(
            first,
            1000 * peak,
            marker="o",
            color=col,
            mec="white",
            ms=6.8,
            mew=1.1,
            zorder=4,
        )
        lift = 0.19 if existing else 0.221
        track = fig.add_axes(
            [left, lift, w, 0.05 if existing else 0.056], xlim=(0, stop), ylim=(0, 1)
        )
        track.set(yticks=[], xticks=np.linspace(0, stop, 5))
        track.tick_params(labelsize=9.3, pad=3)
        track.axhspan(0.23, 0.77, color="#e0e9ef", lw=0)
        if not j:
            track.text(
                -0.06,
                0.5,
                ">150" if existing else "On",
                transform=track.transAxes,
                color=muted,
                ha="right",
                va="center",
                fontsize=9.3,
                weight="bold",
            )
        starts = [t for t, e in events if e == ("above" if existing else "start")]
        ends = [t for t, e in events if e == ("below" if existing else "stop")]
        assert len(starts) == len(ends)
        assert isclose(
            sum(b - a for a, b in zip(starts, ends)),
            duration if existing else runtime,
            abs_tol=1e-7,
        )
        for start, end in zip(starts, ends):
            track.add_patch(Rectangle((start, 0.19), end - start, 0.62, fc=col, lw=0))
    label(fig, 0.525, 0.067, "Minutes from rainfall onset", muted, 9.8, "center")
    save(fig, "existing" if existing else "baseline")


def burst():
    fig = canvas(1.34)
    _, m, C, beta = conditions[-1]
    supply = 600 * m * C * max(r[2] for r in rain) / 360
    pieces = [V(0.15), 600 * pumps[2][1], 600 * beta * 0.08]
    pieces.append(supply - sum(pieces))
    ax = fig.add_axes([0.009, 0.408, 0.982, 0.327], xlim=(0, supply), ylim=(0, 1))
    ax.axis("off")
    label(fig, 0.009, 0.895, "Water arriving in 10 minutes", ink, 10, "left", "bold")
    label(fig, 0.989, 0.895, f"{supply:.1f} m³", ink, 10, "right", "bold")
    left = 0
    for volume, col, txt, tx in zip(
        pieces,
        [navy, teal, "#56768c", red],
        ["Available storage", "Pump II", "Gravity", "Excess"],
        [0.255, 0.638, 0.818, 0.95],
    ):
        ax.add_patch(Rectangle((left, 0), volume, 1, fc=col, ec="white", lw=1))
        ax.text(
            left + volume / 2,
            0.5,
            f"{volume:.2f}",
            ha="center",
            va="center",
            color="white",
            weight="bold",
            fontsize=9.6,
        )
        label(fig, tx, 0.207, txt, col, 9.8, "center", "bold")
        left += volume
    save(fig, "burst")


def envelope():
    fig = canvas(3.62)
    ax = fig.add_axes([0.083, 0.185, 0.888, 0.684])
    horizontal(ax)
    x = np.arange(25, 101)
    peaks = np.array([[solve(a, 5, *case)[0] * 1000 for case in cases] for a in x])
    worst = peaks.max(axis=1)
    assert np.all(peaks.argmax(axis=1) == np.where(x <= 70, 13, 14))
    ax.set(
        xlim=(24, 101),
        ylim=(134, 168),
        yticks=[135, 140, 145, 150, 155, 160, 165],
        xticks=[25, 35, 45, 50, 60, 70, 75, 80, 90, 100],
        ylabel="Worst peak (mm)",
    )
    ax.axhspan(134, 150, fc=mint, lw=0, zorder=-2)
    limit(ax, 150)
    for mask, col, marker in [(x <= 70, storms[1], "o"), (x > 70, storms[2], "D")]:
        ax.scatter(
            x[mask],
            worst[mask],
            s=14,
            c=col,
            edgecolors="none",
            marker=marker,
            zorder=4,
        )
    for n, txt, xy in [
        (50, "Least cost\n149.797 mm", (36, 141.1)),
        (70, "Lowest peak\n138.747 mm", (52, 136.9)),
        (76, "75–77 exceed\nthe limit", (82, 160.5)),
    ]:
        z = worst[n - 25]
        col = red if n == 76 else ink
        ax.plot(n, z, marker="o", ms=8, mew=1.45, mfc="white", mec=col, zorder=5)
        ax.annotate(
            txt,
            (n, z),
            xy,
            ha="left",
            va="center",
            color=col,
            fontsize=9.3,
            weight="bold",
            bbox={"fc": "white" if n == 76 else mint, "ec": "none", "pad": 1.1},
            arrowprops={"arrowstyle": "-", "lw": 1.1, "color": col, "shrinkB": 4},
        )
    ax.text(99.6, 151.1, "150 mm limit", ha="right", color=threshold, fontsize=9.4)
    label(fig, 0.082, 0.954, "Storm setting the peak", ink, 10.4, weight="bold")
    for pos, name, col, mark in [
        (0.474, "Combined / mid", storms[1], "o"),
        (0.754, "Combined / late", storms[2], "D"),
    ]:
        fig.add_artist(
            Line2D(
                [pos - 0.024],
                [0.954],
                transform=fig.transFigure,
                marker=mark,
                ms=6.4,
                color=col,
                lw=0,
            )
        )
        label(fig, pos, 0.954, name, col, 10.1, weight="bold")
    label(fig, 0.51, 0.059, "Effective opening area  ($10^{-3}$ m²)", muted, 10, "center")
    save(fig, "envelope")


def timing():
    # Both panels use the same time and depth scales for the combined late storm.
    fig = canvas(2.72)
    for j, n in enumerate((74, 76)):
        left = 0.085 + j * 0.474
        events = []
        peak, first, _, _, series, _ = solve(n, 5, 4, 2, step=2, full=True, events=events)
        t, h = np.array(series).T
        restart = max(x for x, event in events if event == "start" and x < 70)
        onset = 1000 * np.interp(70, t, h)
        assert isclose(first, 80)
        col = storms[2]
        label(fig, left, .94, f"({chr(97+j)})  {n/1000:.3f} m²", ink, 11.5, weight="bold")
        label(fig, left+.41, .94, f"Restart {restart:.3f} min", col, 11, "right", "bold")
        ax = fig.add_axes([left, .235, .41, .60], xlim=(60, 81), ylim=(0, 174))
        horizontal(ax)
        ax.set(xticks=[60, 65, 70, 75, 80], yticks=[0, 60, 100, 150])
        if not j:
            ax.set_ylabel("Depth (mm)", labelpad=1)
        ax.axvspan(70, 80, color=sky, zorder=-2)
        limit(ax, 150)
        ax.plot(t, h*1000, color=col, lw=2)
        ax.plot(restart, 60, "o", color=ink, ms=6, zorder=5)
        ax.plot(first, peak*1000, "D", color=ink, ms=5)
        ax.annotate(f"{peak*1000:.3f} mm", (first, peak*1000), (60.3, 124),
                    fontsize=10.5, weight="bold", arrowprops=dict(arrowstyle="-", color=ink))
        ax.annotate(f"{onset:.3f} mm", (70, onset), (80.6, 19), ha="right",
                    fontsize=10.5, arrowprops=dict(arrowstyle="-", color=ink))
    label(fig, .52, .055, "Minutes from rainfall onset", muted, 10.5, "center")
    save(fig, "timing")


if __name__ == "__main__":
    overview()
    section()
    hydrographs(True)
    hydrographs(False)
    burst()
    envelope()
    timing()
