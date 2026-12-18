# FLUENTPACE

FLUENTPACE is a desktop application for fuzzy statistical process control with
linguistic data. Measurements or counts are entered together with linguistic
grades (Very Low ... Very High), and the program draws fuzzy control charts and
reports the decisions for each subgroup.

## Features

- Control charts: x̄-R, x̄-s, c, u, p and np
- Fuzzy set extensions: ordinary, Z-number, intuitionistic, Pythagorean,
  Fermatean, picture, spherical and neutrosophic
- Spherical fuzzy x̄-R chart with
  - out-of-control degree of each subgroup and four decision classes
    (in control, borderline, out of control, completely out of control)
  - spread of the fuzzy observations from a repeatability study
    (expanded measurement uncertainty, GUM)
  - Phase I rounds: subgroups can be excluded and the analysis repeated
  - normality checks (skewness/kurtosis z tests, Shapiro-Wilk),
    random-effects ANOVA, Q-Q plots and Nelson rules
  - spherical fuzzy process capability indices Cp, Cpk, Pp, Ppk, Cpm, Cpmk with
    bootstrap intervals and a 10-rule fuzzy inference system on Cpk and the
    Bissell lower confidence bound
- Data entry in the interface or through an Excel form

## Installation

Python 3.8 or newer is required.

```bash
git clone <repository-url>
cd FLUENTPACE
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux / macOS
pip install -r requirements.txt
```

`scipy` is optional. Without it the program uses its own implementation of the
Shapiro-Wilk test (Royston, AS R94) and of the F distribution.

## Usage

Run the program from the repository folder, because the constant tables are read
from the working directory:

```bash
python fluentpace.py
```

1. Choose the number of subgroups, the subgroup size, the control chart and the
   fuzzy set extension.
2. Create a data form in the interface or as an Excel file and fill it in.
   In the Excel form the value cell may hold a number (`3.311`), an interval
   (`3.30-3.32`) or a triangular number (`3.30-3.31-3.32`). Linguistic grades
   may be written in full or abbreviated (`VL`, `L`, `M`, `H`, `VH`).
3. Press **Analyze** (or upload the Excel form). For the spherical x̄-R chart
   the program asks for the repeatability study and the specification limits.
4. The result window shows the charts, the round summary and the capability
   table. Enter subgroups to exclude and press **Re-analyze** for the next round.

The charts and tables are also saved as PNG files (300 dpi) in the working
directory, e.g. `sphericalXR_1.png`, `sphericalXR_4.png`,
`sphericalXR_table.png` and `sphericalXR_cap.png`.

## Example data

`examples/battery_case_study.csv` contains the battery voltage case study:
25 subgroups of size 4 with two linguistic grades per measurement.

## Project structure

| File | Content |
| --- | --- |
| `fluentpace.py` | Main window, data entry and the control chart computations |
| `result_windows.py` | Result windows |
| `spherical_capability.py` | Spherical fuzzy capability indices and the fuzzy inference system |
| `spc_tools.py` | Out-of-control degree, repeatability study, normality tests, data entry helpers |
| `ui_common.py` | Theme and shared widgets |
| `table_1.csv`, `table_2.csv` | Control chart constants (A2, d2, D3, D4, ...) |
| `sWNTable_1.csv`, `sWNTable_2.csv` | Shapiro-Wilk coefficients |
| `language_tr_en.csv` | Interface labels (English / Turkish) |
| `tests/` | Unit tests |

## Tests

```bash
pip install pytest
python -m pytest tests
```
