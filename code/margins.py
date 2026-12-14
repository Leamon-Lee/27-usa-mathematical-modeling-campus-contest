"""Compare all designs for a family of stricter depth limits, in millimetres."""

import csv
from collections import defaultdict

from solve import OUT, ROOT, cases, cost, pumps, write


def study():
    values = defaultdict(list)
    with (OUT / "search.csv").open() as stream:
        for row in csv.DictReader(stream):
            d = (
                round(1000 * float(row["area_m2"])),
                [p[0] for p in pumps].index(row["model"]),
            )
            values[d].append((float(row["peak_m"]), float(row["depth120_m"])))
    assert len(values) == 456 and all(len(v) == len(cases) for v in values.values())
    # The two maxima can come from different storms.
    bounds = {
        d: (max(x for x, y in v), max(y for x, y in v)) for d, v in values.items()
    }
    minimum_peak = min(bounds, key=lambda d: bounds[d][0])
    assert minimum_peak == (70, 5)
    feasible_areas = []
    for n in range(25, 101):
        peak, recovery = bounds[n, 5]
        assert values[n, 5].index(max(values[n, 5])) == (13 if n <= 70 else 14)
        if peak <= 0.15 and recovery <= 0.02:
            feasible_areas.append(n)
    assert feasible_areas == [i for i in range(50, 101) if i not in (75, 76, 77)]
    rows = []
    for delta in range(13):
        eligible = [
            d
            for d, (peak, recovery) in bounds.items()
            if peak <= (150 - delta) / 1000 and recovery <= (20 - delta) / 1000
        ]
        if not eligible:
            assert delta == 12
            break
        d = min(eligible, key=cost)
        peak, recovery = bounds[d]
        rows.append(
            (
                delta,
                len(eligible),
                d[0] / 1000,
                pumps[d[1]][0],
                cost(d),
                (cost(d) - cost((50, 5))),
                peak,
                recovery,
            )
        )
    write(
        "margins.csv",
        "reserve_mm feasible_count area_m2 model CNY added_CNY peak_m depth120_m",
        rows,
    )
    path = ROOT / "report" / "tables"
    path.mkdir(exist_ok=True, parents=True)
    with (path / "margins.tex").open("w", encoding="utf8") as file:
        for delta, count, area, model, total, extra, peak, recovery in rows:
            if delta in (0, 1, 2, 5, 10, 11):
                line = f"{delta} & {area:.3f} & {total:,} & {extra:,} & {peak:.6f} & {recovery:.6f}"
                print(line + r" \\", file=file)
    return rows


if __name__ == "__main__":
    study()
