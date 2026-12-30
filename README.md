# Flood mitigation for a sunken campus plaza

The three submission files are in `submission/`.

- `main.pdf` is the 12-page English report, identical to `report/main.pdf`.
- `result.xlsx` contains the completed results template.
- `code.zip` contains the Python code, three input spreadsheets, blank template,
  LaTeX sources, team information, tables, figures and the three CSV files described below. Extract it before use.

The report can be compiled directly from the extracted archive. To recompute
the numerical results and regenerate the analytical plots, follow the steps below.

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
- `tables.py`, `margins.py`, `diagnostics.py` and `stress.py` generate ten LaTeX table fragments in `report/tables/`.

## Figures

| Figure | File stem | Content |
| --- | --- | --- |
| 1 | plaza-3d | Total catchment and enlarged plaza cutaway |
| 2 | existing | Rainfall, first peak and depth at minute 120 |
| 3 | cumulative | Runoff and gravity discharge through minute 80 |
| 4 | baseline | Pump II operating intervals and depth |
| 5 | burst | Storage shortfall during the ten-minute burst |
| 6 | envelope | Peak over 15 tests for every Pump V opening |
| 7 | timing | Last stop and restart, burst onset and peak for 0.074, 0.076 and 0.078 m² |

The Python scripts also generate four supplementary plots (`overview`, `section`,
`gravity` and `threshold`). Figure 1 is a separate TikZ illustration. Its PDF
is included. To rebuild it, run `xelatex -no-shell-escape plaza-3d.tex` from
`report/figures/` with the standalone class and TikZ installed.

Figures use Arial, with Helvetica and DejaVu Sans as fallbacks.

The tested run used Python 3.14, NumPy 2.5.5, SciPy 1.18.1, Matplotlib 3.11.2 and openpyxl 3.1.5. No internet access is needed once dependencies are installed.

## Compile the report

Use XeLaTeX with Times New Roman and Chinese font support. The included
`apmcmthesis.cls` loads `apmcmthesis.cfg` and reads `team.tex`. Use a full
TeX Live installation with Chinese language support or a MiKTeX installation
with the required packages, including `ctex`, `xeCJK`, `zhnumber` and `float`. Include the cite package and IEEEtran.bst for the 15 references in references.bib.

From the repository root or the extracted archive root, run

```sh
cd report
latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex
```

Without latexmk, run XeLaTeX once on main.tex, run BibTeX on main, then run XeLaTeX twice more. The archive also includes the generated main.bbl.
Check the log for unresolved references. The output is `report/main.pdf`.
After any revision, refresh both the submission PDF and the source archive.

## The last pump cycle in Figure 7

The figure uses the combined late storm with Pump V. The dotted line marks
the start of the final ten-minute burst. Downward triangles mark stops at
20 mm, upward triangles mark restarts at 60 mm and dots mark peak depth.
The script `code/figures.py` exports `results/cycle.csv` with the depth at minute 50, the stop and restart times, storage at
minutes 70 and 80, and the two discharge volumes during the burst.
Each run receives 252 m³ in that interval. Subtract pumping and the change
in storage to recover gravity discharge. The water surface area varies with
depth, so the volume differences cannot be converted with a fixed base area.

## Pump V stress tests

The script `code/stress.py` runs as part of code/run.py. It keeps the official
design search and the workbook unchanged. These tests explore assumptions
about the equipment. They give no annual flood probability.

- For openings of 0.050 to 0.054 m², test each of the 15 rainfall and site
  combinations under nine settings. Use 0, 0.5, 1, 2 or 5 seconds of delay
  at rated flow, or reduce flow by 0.5, 1, 2 or 5 percent with no delay.
  The resulting 675 runs include the nominal comparison cases.
- For all 76 openings, combine a five-second delay and a 0.5 percent loss
  of rated flow under the same 15 combinations (1,140 more runs).
  A start is scheduled each time depth rises to 60 mm, even if the
  rainfall changes before the pump starts. Stops at 20 mm are immediate.
- `results/stress_detail.csv` records the 1,815 individual tests. The independent
  DOP853 integration checks both depth criteria, their 1 mm reserves and
  the volume balance. Its maximum step is 90 s, reduced to 30 s if the
  first depth discrepancy reaches 1e-10 m. The file retains the original
  discrepancy and the final step cap and errors.
- `results/stress.csv` gives 121 summaries with the storms controlling peak and
  minute-120 depth identified separately. Ties use the first matching case.
  Table 14 displays selected peaks in mm. The two limits with 1 mm of
  clearance are 149 and 19 mm. Use the unrounded results for both checks.
