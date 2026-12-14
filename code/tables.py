"""Typeset the reported depths directly from the same unrounded numerical output."""

from solve import OUT, ROOT, json, patterns

one, two, three = json.loads((OUT / "answers.json").read_text())
names = ["Baseline", "Higher rainfall", "Higher runoff", "Reduced drainage", "Combined"]


def table(file, rows):
    def format_cell(v):
        if isinstance(v, str):
            return v
        return f"{v:.6f}"

    body = "\n".join(" & ".join(map(format_cell, row)) + r" \\" for row in rows)
    path = ROOT / "report" / "tables"
    path.mkdir(exist_ok=True, parents=True)
    (path / (file + ".tex")).write_text(body + "\n", encoding="utf8")


table("peaks", [[p, *row] for p, row in zip(patterns, one["B2:D4"])])
table(
    "samples",
    [[t, *row] for t, row in zip([20, 40, 60, 80, 120, 180, 240], one["B8:D14"])],
)
table("baseline", [[p, *row] for p, row in zip(patterns, two["B11:D13"])])
for key, file in [("C13:E24", "stress"), ("C29:E43", "robust")]:
    rows = []
    for i, (x, y, ok) in enumerate(three[key]):
        name = names[i // 3 + (file == "stress")] if not i % 3 else ""
        if i and not i % 3:
            name = r"\addlinespace[4pt] " + name
        rows.append([name, patterns[i % 3], x, y, r"\good" if ok == "Yes" else r"\bad"])
    table(file, rows)
