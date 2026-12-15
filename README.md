# Flood mitigation for a sunken campus plaza

In the repository, the three submission files are in `submission/` — the English report, the completed
workbook and a reproducible code archive. The archive includes all three original
input spreadsheets and the blank results template. Extract it before running.
The code archive contains the source and inputs only. The report PDF and completed workbook are supplied separately. Older template examples in the repository are unused.

## Reproduce the analysis

Use Python 3.11 or later. From the extracted folder or repository root run

```sh
python -m pip install -r code/requirements.txt
python code/run.py
```

To check the separately supplied result workbook, run the following after the computation.
Substitute its actual path if using the extracted archive.

```sh
python code/check_workbook.py submission/result.xlsx
```

The checker only reads the workbook. The computations write the full precision
answers keyed by worksheet order and destination range to `results/answers.json`.
Do not use Python's -O flag as it disables validation assertions.

- `solve.py` routes each 240-minute event. The area argument is in thousandths of a square metre. Internal time is in seconds. Pump 0 means no pump.
- `results/search.csv` contains 6,840 evaluations. Group by area and pump. Require every row in the target conditions to pass, then minimize CNY.
- `results/curves.csv` contains 33 trajectories for the existing system and the two winners. Changing segments are sampled no more than 16 seconds apart. Constant segments are stored by their endpoints. The figures are evaluated directly at higher resolution. Peak and duration calculations use continuous event times.
- `validate.py` independently integrates the depth and outflow equations. In `results/validation.csv`, conditions are numbered 0 to 4 in baseline then attachment order. Storms 0 to 2 are early, mid and late. Duration errors apply only to the existing system.
- `margins.py` evaluates the cost of lowering both depth limits by the same amount. `results/margins.csv` covers the feasible integer reserves from 0 through 11 mm. The contest optimum uses 0 mm.
- `diagnostics.py` checks the first peak, verifies the recession and the two openings near the baseline feasibility boundary, and computes conservative pump exclusions. The 34 rows in `results/bounds.csv` track the cumulative time bounds through 17 depth bands per pump. The program uses rational arithmetic, then rounds time upward and volume downward for the report.
- `figures.py` and `diagnostics.py` generate ten vector figures in `report/figures/` and matching 320 dpi PNG versions in `results/figures/`. The basin cross-section exaggerates the vertical scale.
- `tables.py`, `margins.py` and `diagnostics.py` generate nine LaTeX table fragments in `report/tables/`.

## Figures

| Figure | File stem | Content |
| --- | --- | --- |
| 1 | overview | Maximum depth by condition for both designs |
| 2 | section | Geometry across the 20 m base |
| 3 | gravity | Discharge at four openings and the fixed pipe capacity |
| 4 | threshold | Last seconds before the late storm stops with Pump II |
| 5 | existing | Rainfall, depth and time above 150 mm |
| 6 | cumulative | Runoff and gravity discharge through minute 80 |
| 7 | baseline | Pump II operating intervals and depth |
| 8 | burst | Storage shortfall during the ten-minute burst |
| 9 | envelope | Peak over 15 tests for every Pump V opening |
| 10 | timing | Last restart before the late burst |

The tested run used Python 3.14, NumPy 2.5.5, SciPy 1.18.1, Matplotlib 3.11.2 and openpyxl 3.1.5. No internet access is needed once dependencies are installed.

## Compile the report

The complete LaTeX source is included. Run from the project root after regenerating the figures and tables.

```sh
cd report
xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error main.tex
```

The output is `report/main.pdf`. The article uses geometry, amsmath, booktabs,
graphicx, xcolor and fancyhdr. Construction costs are in CNY. All data and
physical assumptions come from the supplied contest statement and attachments.
