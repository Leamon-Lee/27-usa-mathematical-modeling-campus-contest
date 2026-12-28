"""Analytical checks and worked examples for the three contest problems."""

from fractions import Fraction as F
from math import ceil, floor, isclose, isqrt, sqrt

import numpy as np
from figures import (
    canvas,
    horizontal,
    ink,
    label,
    limit,
    muted,
    navy,
    red,
    save,
    sky,
    storms,
    teal,
)
from matplotlib.lines import Line2D
from solve import (
    ROOT,
    V,
    conditions,
    elapsed,
    inflow,
    patterns,
    pumps,
    rain,
    solve,
    write,
)

TABLES = ROOT / "report" / "tables"
TABLES.mkdir(exist_ok=True, parents=True)


def tex(name, rows):
    with (TABLES / f"{name}.tex").open("w", encoding="utf8") as file:
        for row in rows:
            print(" & ".join(map(str, row)) + r" \\", file=file)


def gravity():
    fig = canvas(2.72)
    ax = fig.add_axes([0.091, 0.225, 0.60, 0.72])
    horizontal(ax)
    h = np.linspace(0, 0.165, 1001)
    ax.set(
        xlim=(0, 165),
        ylim=(0, 0.09),
        xticks=[0, 30, 60, 90, 120, 150],
        yticks=[0, 0.02, 0.04, 0.06, 0.08],
        ylabel="Gravity flow (m³/s)",
        xlabel="Depth (mm)",
    )
    ax.axvline(150, color=red, lw=1.1, ls=(0, (3, 2)))
    ax.axhline(0.08, color=muted, lw=1.0, ls=(0, (3, 2)))
    ax.text(3, 0.082, "Pipe capacity", color=muted, fontsize=9.5)
    for j, (n, col, kind) in enumerate(
        [(100, ink, "-"), (77, navy, "--"), (50, teal, "-"), (25, storms[2], "--")]
    ):
        k = 0.62 * n / 1000 * sqrt(19.62)
        ax.plot(1000 * h, np.minimum(0.08, k * np.sqrt(h)), lw=2, ls=kind, color=col)
        hc = (0.08 / k) ** 2
        if hc <= 0.15:
            ax.plot(1000 * hc, 0.08, "o", ms=7, color=col, mec="white", mew=1, zorder=4)
        y = 0.73 - j * 0.145
        fig.add_artist(
            Line2D(
                [0.728, 0.785],
                [y, y],
                ls=kind,
                lw=2.1,
                color=col,
                transform=fig.transFigure,
            )
        )
        label(fig, 0.811, y, f"{n / 1000:.3f} m²", col, 10.5, weight="bold")
    label(fig, 0.726, 0.9, "Opening area", ink, 10.5, weight="bold")
    save(fig, "gravity")


def threshold():
    # Extend the last inflow only in the travel-time calculation, never in the simulation.
    rows = []
    fig = canvas(2.90)
    ax = fig.add_axes([0.101, 0.247, 0.85, 0.69])
    horizontal(ax)
    ax.set(
        xlim=(79.6, 80.3),
        ylim=(146.6, 151.8),
        yticks=[147, 148, 149, 150, 151],
        xticks=[79.6, 79.7, 79.8, 79.9, 80, 80.1, 80.2, 80.3],
        xlabel="Minutes from rainfall onset",
        ylabel="Depth (mm)",
    )
    ax.axvspan(80, 80.3, fc=sky, lw=0, zorder=-2)
    ax.axvline(80, color=muted, lw=1.1, ls=(0, (2, 2)))
    limit(ax, 150)
    ax.text(79.605, 150.23, "150 mm ceiling", fontsize=9.4, color=red)
    ax.text(80.015, 151.25, "Rain has stopped", color=muted, fontsize=9.5)
    for a, col, style in [(76, red, "--"), (77, teal, "-")]:
        events = []
        peak, first, duration, _, points, _ = solve(
            a, 2, 0, 2, full=True, events=events
        )
        h0 = dict(points)[70]
        q = inflow(0, 2)[-4][1]
        k = 0.62 * a / 1000 * sqrt(19.62)
        rate = pumps[2][1]
        hc = (0.08 / k) ** 2
        to_cap = elapsed(h0, hc, q - rate, k, 0.08)
        to_limit = elapsed(h0, 0.15, q - rate, k, 0.08)
        assert h0 < hc < peak and first == 80 and 0 < to_cap < 600
        assert isclose(
            V(peak), V(hc) + (600 - to_cap) * (q - rate - 0.08), abs_tol=1e-9
        )
        assert (to_limit > 600) == (peak < 0.15)
        if a == 76:
            cross = [t for t, key in events if key in ("above", "below")]
            assert isclose(cross[0], 70 + to_limit / 60)
            assert isclose(cross[1] - cross[0], duration)
        rows.append(
            [
                f"{a / 1000:.3f}",
                f"{h0:.6f}",
                f"{hc:.6f}",
                f"{to_cap:.6f}",
                f"{to_limit:.6f}",
                f"{peak:.6f}",
            ]
        )
        # All points in the zoom lie above the cap depth, except possibly the tails.
        t, h = np.array(solve(a, 2, 0, 2, step=1, full=True)[4]).T
        ax.plot(t, h * 1000, color=col, lw=2, ls=style)
        ax.plot(first, peak * 1000, "o", ms=7, color=col, mec="white", mew=1, zorder=5)
        ax.text(
            79.63 if a == 76 else 79.81,
            149.10 if a == 76 else 147.56,
            f"{a / 1000:.3f} m²",
            color=col,
            fontsize=10.3,
            weight="bold",
        )
    save(fig, "threshold")
    tex("threshold", rows)


def recovery():
    k = 0.62 * 0.025 * sqrt(19.62)

    def primitive(h):
        return sqrt(h) * (1600 + 400 * h + 40 * h * h)

    fig = canvas(2.97)
    axes = [fig.add_axes([x, 0.233, 0.267, 0.58]) for x in (0.086, 0.565)]
    for i, ax in enumerate(axes):
        horizontal(ax)
        ax.set(
            xlim=(0, 80),
            xticks=range(0, 81, 20),
            ylim=(0, 610 if i == 0 else 215),
            xlabel="Time (min)",
        )
        ax.set_ylabel("Volume (m³)")
        label(
            fig,
            [0.086, 0.565][i],
            0.921,
            ["a    Cumulative runoff", "b    Gravity discharge"][i],
            ink,
            10.6,
            weight="bold",
        )
    rows = []
    totals = []
    for j, (name, col, style) in enumerate(zip(patterns, storms, ["-", "--", ":"])):
        events = []
        peak, first, duration, depths, points, _ = solve(
            25, 0, 0, j, step=6, full=True, events=events
        )
        up, down = [t for t, _ in events]
        rec = 80 + (primitive(depths[3]) - primitive(0.15)) / (60 * k)
        assert abs(down - rec) < 1e-9 and abs(rec - up - duration) < 1e-9
        flux = inflow(0, j)
        idx = int(first / 10)
        discharge = k * sqrt(peak)
        assert flux[idx - 1][1] > discharge > flux[idx][1]
        t, h = np.array([(t, h) for t, h in points if t <= 80]).T
        R = np.interp(
            t, np.arange(0, 81, 10), np.r_[0, np.cumsum([600 * q for _, q in flux[:8]])]
        )
        totals.append(R)
        D = R - V(h)
        for ax, values in zip(axes, (R, D)):
            ax.plot(t, values, color=col, ls=style, lw=2.3)
        axes[1].text(
            81.4,
            D[-1],
            f"{name}  {D[-1]:.1f}",
            color=col,
            weight="bold",
            fontsize=9.5,
            va="center",
        )
        rows.append(
            [name, f"{up:.6f}", f"{down:.6f}", f"{discharge:.6f}", f"{D[-1]:.3f}"]
        )
    assert np.min(np.array(totals[:-1]) - np.array(totals[1:])) >= -1e-9
    axes[0].text(81.4, totals[0][-1], "573.3 m³", va="center", fontsize=10)
    axes[0].text(81.4, 500, "All storms", va="center", fontsize=9)
    tex("crossings", rows)
    save(fig, "cumulative")


def volume(h):
    """Exact storage for rational depths."""
    return 800 * h + 300 * h * h + F(100, 3) * h**3


def bound(c, p):
    """Dominating gravity and pump. All proof inequalities use exact rational numbers."""
    beta = F(str(conditions[c][3]))
    C = F(str(conditions[c][2]))
    m = F(str(conditions[c][1]))
    P = F(str(pumps[p][1]))
    initial, following = [m * C * row[2] / 360 for row in rain[:2]]
    assert rain[1][2] == rain[2][2]
    cap = beta * F(8, 100)
    t = F(0)
    records = []
    for i in range(1, 18):
        h = F(i, 200)
        # G(a=0.100,h) before saturation squared. Round its root upward.
        g2 = (beta * F(62, 1000)) ** 2 * F(1962, 100) * h
        scale = 10**9
        g = F(isqrt((g2 * scale**2) // 1) + 1, scale)
        assert g * g >= g2
        flow = min(cap, g) + (P if i > 12 else 0)
        assert initial > flow
        t += (volume(h) - volume(h - F(1, 200))) / (initial - flow)
        records.append((pumps[p][0], float(h), float(flow), float(t)))
    assert t < 600
    v10 = volume(F(85, 1000)) + (initial - cap - P) * (600 - t)
    vtest = v10
    if not c:
        assert following > cap + P
        vtest += 1200 * (following - cap - P)
    assert vtest > volume(F(15, 100))
    row = [
        pumps[p][0],
        f"{ceil(10**6 * t) / 10**6:.6f}",
        f"{floor(v10 * 10**6) / 10**6:.6f}",
        30 if not c else 10,
        f"{floor(vtest * 10**6) / 10**6:.6f}",
    ]
    return row, records


def proof():
    base, b1 = bound(0, 1)
    combined, b2 = bound(4, 4)
    tex("bounds", [base, combined])
    write("bounds.csv", "pump depth_m max_outflow_m3_s upper_seconds", b1 + b2)


if __name__ == "__main__":
    gravity()
    threshold()
    recovery()
    proof()
