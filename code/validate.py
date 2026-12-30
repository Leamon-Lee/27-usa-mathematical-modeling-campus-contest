"""Independent time-domain check of both optima, boundaries and all close calls."""

import numpy as np
from scipy.integrate import solve_ivp
from solve import (
    OUT,
    V,
    cases,
    conditions,
    cost,
    csv,
    ok,
    patterns,
    product,
    pumps,
    rain,
    solve,
    sqrt,
    times,
    write,
)


def check(a, p, c, j, limit, *, delay=0, efficiency=1):
    """Integrate depth and cumulative discharge, splitting at any delayed start."""
    assert delay >= 0 and 0 < efficiency <= 1
    m, C, b = conditions[c][1:]
    on = False
    start_at = None
    t = h = out = total = peak = first = above = 0.0
    residual = 0.0
    data = []
    for minute in [10, 20, 30, 40, 50, 60, 70, 80, 120, 180, 240]:
        q = (
            rain[minute // 10 - 1][2 + j] * 0.001 / 3600 * 10000 * C * m
            if minute <= 80
            else 0.0
        )
        end = minute * 60
        total += q * (end - t)
        while t < end:
            if h == 0 and q == 0:
                t = end
                break

            def rhs(t, y, on=on, q=q):
                x = max(y[0], 0.0)
                flow = (
                    b * min(0.08, 0.62 * (a / 1000) * sqrt(2 * 9.81 * x))
                    + on * pumps[p][1] * efficiency
                )
                return [(q - flow) / ((40 + 10 * x) * (20 + 10 * x)), flow]

            def stop(t, y, on=on):
                if start_at is not None:
                    return -1.0  # A start is already scheduled.
                return y[0] - (0.02 if on else 0.06 if p else 0.8)

            stop.terminal = True
            stop.direction = -1 if on else 1

            def dry(t, y):
                return y[0]

            dry.direction = -1
            dry.terminal = True

            def threshold(t, y):
                return y[0] - 0.15

            sol = solve_ivp(
                rhs,
                (t, end if start_at is None else min(end, start_at)),
                (h, out),
                method="DOP853",
                max_step=limit,
                rtol=2e-12,
                atol=[2e-14, 1e-10],
                events=[stop, dry, threshold],
            )
            assert sol.success
            points = [t, *sol.t_events[2], sol.t[-1]]
            if h > 0.15:
                above += points[1] - t
            elif len(points) > 2:
                above += points[-1] - points[1]
            t = sol.t[-1]
            h, out = sol.y[:, -1]
            if len(sol.t_events[1]):
                h = 0.0
            if len(sol.t_events[0]):
                if on:
                    on = False
                else:
                    start_at = t + delay
            if t == start_at:
                assert h > 0.02
                on = True
                start_at = None
            if h > peak:
                peak, first = h, t / 60
            residual = max(residual, abs(total - q * (end - t) - out - V(h)))
        if minute in times:
            data.append(h)
    return peak, first, above / 60, data, residual


def run():
    designs = list(product(range(25, 101), range(6)))
    group = {d: [] for d in designs}
    checks = set()
    with (OUT / "search.csv").open() as file:
        for row in csv.DictReader(file):
            d = (
                round(float(row["area_m2"]) * 1000),
                [x[0] for x in pumps].index(row["model"]),
            )
            c, j = cases[len(group[d])]
            assert (
                row["condition"] == conditions[c][0] and row["pattern"] == patterns[j]
            )
            x, y = float(row["peak_m"]), float(row["depth120_m"])
            assert ok((x, y)) == (row["pass"] == "True") and cost(d) == int(row["CNY"])
            group[d].append((x, y))
            if abs(x - 0.15) < 0.0005 or abs(y - 0.02) < 0.0005:
                checks.add((*d, c, j))
    assert all(len(v) == 15 for v in group.values())
    for n, winner, size in [(3, (77, 2), 252), (15, (50, 5), 48)]:
        good = [d for d in designs if all(map(ok, group[d][:n]))]
        assert len(good) == size and [d for d in good if cost(d) <= cost(winner)] == [
            winner
        ]
    for d in [
        (25, 0),
        (77, 2),
        (76, 2),
        (49, 5),
        (50, 5),
        (74, 5),
        (75, 5),
        (76, 5),
        (77, 5),
        (78, 5),
    ]:
        checks.update((*d, c, j) for c, j in cases if d[1] or not c)
    # The sensitivity table uses a separate pair of limits for each row.
    # Find its winners from scratch, then test every storm for each one.
    for reserve in range(12):
        winner = min(
            (
                d
                for d in designs
                if all(
                    max(x * 1000 - 150, y * 1000 - 20) <= -reserve for x, y in group[d]
                )
            ),
            key=cost,
        )
        checks.update((*winner, c, j) for c, j in cases)
    # Also verify each pump class's minimax peak and the largest depth in the search.
    for pump in range(len(pumps)):
        best = min((d for d in designs if d[1] == pump), key=lambda d: max(group[d]))
        worst_case = group[best].index(max(group[best]))
        checks.add((*best, *cases[worst_case]))
    highest = max(designs, key=lambda d: max(group[d]))
    checks.add((*highest, *cases[group[highest].index(max(group[highest]))]))
    rows = []
    for limit in (90, 30):
        for args in sorted(checks):
            a, p, c, j = args
            x, t, s, h, e = check(*args, limit)
            X, T, S, H = solve(*args, full=True)[:4]
            err = max(abs(x - X), max(abs(i - l) for i, l in zip(h, H)))
            assert ok((x, h[4])) == ok((X, H[4])) and err < 1e-8 and e < 1e-5, (
                args,
                err,
                e,
            )
            assert (X, H[4]) == group[a, p][3 * c + j]
            assert np.all(np.round([x, h[4]], 6) == np.round([X, H[4]], 6)), args
            if (a, p, c) == (25, 0, 0):
                assert round(t, 6) == round(T, 6) and round(s, 6) == round(S, 6)
            if (a, p) in [(25, 0), (77, 2), (50, 5)]:
                assert np.all(np.round([x, *h], 6) == np.round([X, *H], 6)), args
            rows.append(
                [
                    limit,
                    a,
                    p,
                    c,
                    j,
                    err,
                    e,
                    abs(s - S) if (a, p, c) == (25, 0, 0) else 0,
                ]
            )
        print(
            limit,
            len(checks),
            np.max(np.array(rows[-len(checks) :])[:, 5:], axis=0),
            flush=True,
        )
    write(
        "validation.csv",
        "max_step_s area_1e3 pump_index condition_index storm_index depth_error_m balance_m3 existing_duration_error_min",
        rows,
    )


if __name__ == "__main__":
    run()
