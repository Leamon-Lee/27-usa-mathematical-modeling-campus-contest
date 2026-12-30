"""Continuous-event routing. SI units inside solve(), minutes in exported files."""

import csv
import json
from itertools import product
from math import inf, log, sqrt
from pathlib import Path

from openpyxl import load_workbook
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[1]
SRC = next((ROOT / "source").glob("*/Attachment_1*.xlsx")).parent
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)


def read(n):
    book = load_workbook(next(SRC.glob(f"Attachment_{n}*.xlsx")), data_only=True)
    return list(book.active.values)[1:]


rain, pumps = read(1), read(2)
conditions = [("Baseline", 1, 0.8, 1)] + read(3)
patterns = ["Early", "Mid", "Late"]
cases = list(product(range(5), range(3)))
times = [20, 40, 60, 80, 120, 180, 240]
assert [(r[0], r[1]) for r in rain] == [(i, i + 10) for i in range(0, 80, 10)]
assert all(sum(r[j + 2] for r in rain) == 430 for j in range(3))


def inflow(c, j):
    _, m, C, _ = conditions[c]
    return [(r[1] * 60, r[j + 2] * m * C / 360) for r in rain] + [
        (7200, 0),
        (10800, 0),
        (14400, 0),
    ]


def V(h):
    return h * (800 + h * (300 + h * 100 / 3))


def elapsed(h, u, r, k, cap):
    """Time between depths for net input r before gravity. Split at pipe saturation."""
    if h == u:
        return 0.0
    if h > u:
        return elapsed(u, h, r, k, cap)
    z = (cap / k) ** 2
    t = 0.0
    if u > z:
        if cap == r:
            return inf
        t = (V(u) - V(max(z, h))) / abs(r - cap)
        if h >= z:
            return t
        u = z
    x, y = sqrt(h), sqrt(u)
    # Integral J_n = integral_x^y s^n/(r-k*s) ds. Dry endpoint is removable.
    if r == 0:
        return t + ((1600 * (y - x) + 400 * (y**3 - x**3) + 40 * (y**5 - x**5)) / k)
    a, b = r - k * x, r - k * y
    if a * b <= 0:
        return inf
    J = log(abs(a / b)) / k
    total = 0.0
    for n, w in enumerate((1600, 0, 1200, 0, 200), 1):
        J = (r * J - (y**n - x**n) / n) / k
        total += w * J
    return t + abs(total)


def solve(mm, p, c, j, step=None, full=False, events=None, *, delay=0, efficiency=1):
    """Route one design. Optionally log switches and 150 mm crossings in minutes."""
    beta = conditions[c][3]
    k, cap = 0.62 * mm / 1000 * sqrt(19.62) * beta, 0.08 * beta
    assert delay >= 0 and 0 < efficiency <= 1
    rate = pumps[p][1] * efficiency
    pending = inf
    t = h = peak = first = above = runtime = 0.0
    on = False
    curve = [(0.0, 0.0)]
    depths = {}
    for end, q in inflow(c, j):
        while t < end:
            boundary = min(end, pending)
            r = q - rate * on
            f = r - min(k * sqrt(h), cap)
            rising = f > 0
            target = (
                (0.06 if rate and not on and pending == inf else 0.8) if rising else (0.02 if on else 0.0)
            )
            if abs(f) < 1e-15:
                target = h
            if target == h:
                u, dt = h, boundary - t
            else:
                if 0 < r <= cap:
                    eq = (r / k) ** 2
                    if min(h, target) <= eq <= max(h, target):
                        target = eq

                def travel(x, h=h, r=r):
                    return elapsed(h, x, r, k, cap)

                def position(seconds, h=h, target=target, travel=travel):
                    return brentq(lambda x: travel(x) - seconds, h, target, xtol=2e-15)

                duration = travel(target)
                dt = min(boundary - t, duration)
                u = target if duration <= boundary - t else position(dt)
                if step:
                    for offset in range(step, int(dt), step):
                        curve.append(((t + offset) / 60, position(offset)))
                if min(h, u) < 0.15 < max(h, u):
                    crossing = travel(0.15)
                    above += dt - crossing if rising else crossing
                    if events is not None:
                        events.append(
                            ((t + crossing) / 60, "above" if rising else "below")
                        )
            if min(h, u) >= 0.15 and max(h, u) > 0.15:
                above += dt
            runtime += on * dt
            t = boundary if dt == boundary - t else t + dt
            h = u
            assert 0 <= h < 0.8 and dt > 0
            if h > peak:
                peak, first = h, t / 60
            if rate and not on and pending == inf and h == 0.06:
                pending = t + delay
            if t == pending:
                # A start command persists across rainfall changes.
                assert h > 0.02
                pending = inf
                on = True
                if events is not None:
                    events.append((t / 60, "start"))
            elif on and h == 0.02:
                on = False
                if events is not None:
                    events.append((t / 60, "stop"))
            curve.append((t / 60, h))
        depths[end // 60] = h
    if full:
        return peak, first, above / 60, [depths[i] for i in times], curve, runtime / 60
    return peak, depths[120]


def cost(d):
    return (d[0] - 25) * 300 + pumps[d[1]][2]


def ok(pair):
    return pair[0] <= 0.15 and pair[1] <= 0.02


def write(name, headers, rows):
    with (OUT / name).open("w", newline="", encoding="utf8") as file:
        w = csv.writer(file)
        w.writerow(headers.split())
        w.writerows(rows)


def main():
    designs = sorted(product(range(25, 101), range(6)), key=cost)
    values = {d: [solve(*d, *s) for s in cases] for d in designs}
    write(
        "search.csv",
        "area_m2 model CNY condition pattern peak_m depth120_m pass",
        (
            (
                a / 1000,
                pumps[p][0],
                cost((a, p)),
                conditions[c][0],
                patterns[j],
                *v,
                ok(v),
            )
            for (a, p), row in values.items()
            for (c, j), v in zip(cases, row)
        ),
    )
    existing = [solve(25, 0, 0, j, 15, True) for j in range(3)]
    for row in existing:
        print(row[:4])
    sheets = [
        {
            "B2:D4": [list(x[:3]) for x in existing],
            "B8:D14": list(zip(*(x[3] for x in existing))),
        }
    ]
    best = []
    for count in (3, 15):
        valid = [d for d in designs if all(map(ok, values[d][:count]))]
        a, p = d = valid[0]
        best.append(d)
        print(
            "winner",
            d,
            cost(d),
            "cheaper",
            sum(cost(v) < cost(d) for v in designs),
            "valid",
            len(valid),
            "ties",
            [v for v in valid if cost(v) == cost(d)],
        )
        print(
            "first by pump",
            [next((v for v in valid if v[1] == i), None) for i in range(6)],
        )
        print(
            "previous",
            max(values[a - 1, p][:count]),
            max(y for x, y in values[a - 1, p][:count]),
        )
        for s, v in zip(cases, values[d]):
            print(s, *v, ok(v))
        fields = [a / 1000, *pumps[p][:2], 300 * (a - 25), pumps[p][2], cost(d)]
        if count == 15:
            fields.append(cost(d) - cost(best[0]))

        def block(key):
            return [[x, y, "Yes" if ok((x, y)) else "No"] for x, y in values[key]]

        sheet = {f"B2:B{len(fields) + 1}": [[x] for x in fields]}
        if count == 3:
            sheet["B11:D13"] = block(d)[:3]
        else:
            sheet.update({"C13:E24": block(best[0])[3:], "C29:E43": block(d)})
        sheets.append(sheet)
    (OUT / "answers.json").write_text(json.dumps(sheets, indent=2))
    write(
        "curves.csv",
        "area_m2 model condition pattern minute depth_m",
        (
            (a / 1000, pumps[p][0], conditions[c][0], patterns[j], t, h)
            for a, p in [(25, 0)] + best
            for c, j in cases
            if p or not c
            for t, h in solve(a, p, c, j, 15, True)[4]
        ),
    )
    return best


if __name__ == "__main__":
    main()
