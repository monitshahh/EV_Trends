# Electric Vehicle Registration Snapshot Analysis

A reproducible Python data analytics portfolio project developed from the original EV Trends coursework. It investigates vehicle composition by model year, geography, manufacturer and powertrain, then compares a linear regression baseline with a simple holdout benchmark.

## Findings from the bundled sample

| Metric | Result |
| --- | ---: |
| Vehicle records / unique DOL IDs | 999 / 999 |
| Battery electric (BEV) | 744 (74.5%) |
| Plug-in hybrid (PHEV) | 255 (25.5%) |
| Tesla records | 393 (39.3%) |
| King County, WA records | 500 |
| Known positive electric range | 583 |
| Unknown electric range | 416 |
| Observed model years | 2011–2026 |

These descriptive counts were independently computed from the checked-in CSV. They are not statewide population estimates. The sampling method and original extraction date are unconfirmed.

## Reproducible setup

Python 3.13 is the locally tested interpreter. Clone the repository, open its root, and create a virtual environment:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python ev_analysis.py
```

The script reads the exact bundled filename by default and writes aggregate CSVs, a JSON summary and two PNG charts to `reports/`. Override inputs/output with `--data PATH --out PATH`. No API keys, downloads or external data services are required. The core dependency versions are pinned to the tested environment; transitive versions are not locked.

For an interactive walkthrough, install `requirements-notebook.txt`, start `python -m notebook` from the repository root, and open [EV_Analysis.ipynb](EV_Analysis.ipynb). Run all cells. The notebook imports the same analysis functions as the CLI, avoiding duplicated logic.

## Methodology

- Validate required fields and model years; remove duplicate analytical records only for the same vehicle identity. Reject conflicting records for a DOL Vehicle ID.
- Preserve distinct vehicles that share model, year and region; do not deduplicate on attributes alone.
- Use a consistent cleaned dataset. Missing county does not remove a record from non-geographic analyses.
- Treat zero, non-numeric and negative electric range as missing, not zero-mile vehicles. Separate BEV/PHEV range comparisons and require at least five known values per make/type group.
- Produce counts by state/county, make, make/model, EV type and model year, and reported-range summaries.
- Fit linear regression on model-year cohorts 2011–2022 and evaluate on 2023–2026. Compare against the last training cohort count.

## Baseline evaluation

Using model-year counts independently extracted from the bundled CSV:

| Model | Holdout mean absolute error (vehicle records) |
| --- | ---: |
| Linear regression | 47.73 |
| Last training cohort count | 48.00 |

The tiny difference is not evidence of robust predictive power. Model year is a vehicle attribute, not a time series of registrations. The sample is cross-sectional; neither this model nor its holdout error supports forecasting future adoption. A genuine adoption study would need longitudinal registration or population history.

## Repository layout

| Path | Purpose |
| --- | --- |
| `ev_analysis.py` | Canonical cleaning, descriptive analysis, evaluation and report generation |
| [EV_Analysis.ipynb](EV_Analysis.ipynb) | Interactive walkthrough using the canonical code |
| `test_ev_analysis.py` | Six synthetic-data tests, including end-to-end report generation |
| `test_snapshot.py` | Regression check against the bundled sample |
| `requirements*.txt` | Pinned core and optional notebook dependencies |
| `Smaller_Electric_Vehicle_Population_Data (1).csv` | Original bundled sample (unchanged) |
| `Course_Project.ipynb`, `Course_Project (2).ipynb` | Original coursework preserved verbatim; historical outputs and paths may not match the bundled sample |
| `reports/` | Generated local results (ignored by Git) |

## Data provenance and limitations

The bundled schema matches [Washington State DOL Electric Vehicle Population Data](https://data.wa.gov/Transportation/Electric-Vehicle-Population-Data/f6w7-q2d2). DOL defines zero range as unresearched and model year as the VIN-decoded model year. The original sample selection method, download date and source snapshot version are not documented; no assumption of random sampling is made. For a future time-series study see [Electric Vehicle Population Size History](https://data.wa.gov/Transportation/Electric-Vehicle-Population-Size-History/d886-d5q2). No record-level identifiers are written into the generated reports.

## Verification

Six synthetic tests passed in a local Python 3.13 environment during the revision. The raw GitHub CSV was independently parsed for the counts above; the holdout metrics were computed with the Python analysis function using those cohort counts. The execution environment could not download the CSV into its filesystem, so the full Python run on the bundled file and notebook execution remain to be verified. Run the commands above; the snapshot regression test provides an explicit check on the actual dataset. No model accuracy or production claim is made.

Original coursework is retained for attribution and historical context; use the new analysis notebook and CLI for the corrected portfolio version.
