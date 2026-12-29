"""One-factor tests for Pump V. Each start is delayed, stops remain instant."""
from solve import ROOT, cases, solve, write, ok

settings = [(s, 1) for s in (0, .5, 1, 2, 5)]
settings += [(0, e) for e in (.995, .99, .98, .95)]
rows = []
for delay, efficiency in settings:
    for a in range(50, 55):
        tests = [solve(a, 5, c, j, delay=delay, efficiency=efficiency) for c, j in cases]
        peak, recovery = map(max, zip(*tests))
        assert ok((peak, recovery)) == all(map(ok, tests))
        rows.append((delay, efficiency, a / 1000, peak, recovery, ok((peak, recovery))))
write("stress.csv", "delay_s flow_fraction area_m2 peak_m h120_m pass", rows)
print("Stress tests:", len(rows) * len(cases), "routes")

table = ROOT / "report" / "tables" / "pump_tests.tex"
with table.open("w", encoding="utf8") as out:
    for i, (delay, efficiency) in enumerate(settings):
        label = f"{delay} s delay" if delay else "Rated flow"
        if efficiency < 1:
            label = f"{100*(1-efficiency):g}" + r"\% flow loss"
        values = [f"{1000*r[3]:.3f}" for r in rows[5*i:5*i+5]]
        print(" & ".join([label, *values]) + r"\\", file=out)
