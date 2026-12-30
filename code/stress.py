"""Pump V tests. Apply each perturbation to all starts or all running periods."""

from solve import ROOT, cases, conditions, cost, ok, patterns, solve, times, write
from validate import check

SINGLE = [(s, 1) for s in (0, .5, 1, 2, 5)] + [(0, f) for f in (.995, .99, .98, .95)]
JOINT = (5, .995)
SELECTED = [
    ((0, 1), "Rated flow, no delay"),
    ((1, 1), "1 s delay"),
    ((2, 1), "2 s delay"),
    ((5, 1), "5 s delay"),
    ((0, .995), r"0.5\% flow loss"),
    (JOINT, r"5 s + 0.5\% loss"),
]


def evaluate(a, delay, fraction):
    """Cross-check every trajectory before retaining its two design metrics."""
    for c, j in cases:
        params = dict(delay=delay, efficiency=fraction)
        peak, depth = solve(a, 5, c, j, **params)
        # Reduce the maximum step if a nonsmooth flow transition needs refinement.
        for limit in (90, 30):
            ref_peak, _, _, samples, balance = check(a, 5, c, j, limit, **params)
            ref_depth = samples[times.index(120)]
            errors = abs(peak - ref_peak), abs(depth - ref_depth)
            if limit == 90:
                initial_error = max(errors)
            assert balance < 1e-5, (a, delay, fraction, c, j)
            for reserve in (0, .001):
                assert ok((peak + reserve, depth + reserve)) == ok(
                    (ref_peak + reserve, ref_depth + reserve)
                ), (a, delay, fraction, c, j, reserve)
            if max(errors) < 1e-10:
                break
        assert max(errors) < 1e-8, (a, delay, fraction, c, j)
        assert round(peak, 6) == round(ref_peak, 6)
        assert round(depth, 6) == round(ref_depth, 6)
        yield (
            delay, fraction, a / 1000, conditions[c][0], patterns[j],
            peak, depth, ok((peak, depth)), *errors, balance, limit, initial_error,
        )


def run():
    details, summary = [], []
    maxima = {}
    for settings in [*SINGLE, JOINT]:
        openings = range(25, 101) if settings == JOINT else range(50, 55)
        for a in openings:
            rows = list(evaluate(a, *settings))
            details.extend(rows)
            # The two maxima need not occur in the same storm.
            high = max(rows, key=lambda row: row[5])
            late = max(rows, key=lambda row: row[6])
            pair = high[5], late[6]
            maxima[settings, a] = pair
            summary.append(
                (*settings, a / 1000, *pair, ok(pair), *high[3:5], *late[3:5])
            )
    assert len(details) == 675 + 1140
    for d, expected in [(0, 54), (1, 56)]:
        feasible = []
        for a in range(25, 101):
            peak, depth = maxima[JOINT, a]
            if peak <= (150 - d) / 1000 and depth <= (20 - d) / 1000:
                feasible.append(a)
        assert min(feasible) == expected
        print(f"Joint test, {d} mm reserve: {expected/1000:.3f} m2, CNY {cost((expected, 5))}")
    write(
        "stress_detail.csv",
        "delay_s flow_fraction area_m2 condition pattern peak_m h120_m pass "
        "peak_error_m h120_error_m balance_m3 max_step_s initial_depth_error_m",
        details,
    )
    write(
        "stress.csv",
        "delay_s flow_fraction area_m2 peak_m h120_m pass "
        "peak_condition peak_pattern h120_condition h120_pattern",
        summary,
    )
    table = ROOT / "report" / "tables" / "pump_tests.tex"
    table.parent.mkdir(parents=True, exist_ok=True)
    with table.open("w", encoding="utf8") as out:
        for settings, label in SELECTED:
            values = [f"{1000*maxima[settings, a][0]:.3f}" for a in range(50, 55)]
            print(" & ".join([label, *values]) + r"\\", file=out)
    print(len(details), "Pump V routes checked against DOP853")


if __name__ == "__main__":
    run()
