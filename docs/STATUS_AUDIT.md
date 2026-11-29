# Project status — Group 1 (29 Nov 2026)

What is really in the repository on `main`, the day before the final presentation (30 Nov) and two weeks before the
Moodle release (14 Dec). The first version of this audit (2 Nov) compared the repository with the professor's review
slide; this version replaces it. Item by item against the Product Backlog: [backlog coverage](BACKLOG_COVERAGE.md).
Scale: 🟢 code/data in the repo · 🟡 partial · 🔴 only described in a report · ⚪ not started.

## Who did what

From the git history on `main` (authors of the commits). Commits made with "Add files via upload" can contain work of
several people, so this is a guide, not a full record.

| Who | What (in repo) |
|---|---|
| Roberto Moran | raw data `data/raw/*.xlsx` |
| Massucco | first pipeline in `src/`: loader, unify, save_parquet, clean (rules R1–R12), check_utc, build_calendar, download_weather, download_price_omie, merge_external, model_test; cleaned zone files |
| raffaelesimo, gabrielegrazzinii | cleaned data files (`data/Storey1_cleaned_data.xlsx`, zone files, `src/clean_zones.py`, `src/build_zone_files.py`) |
| Emma Hendriks | repo structure, frozen dataset + manifest, tests, README; EDA, models, anomalies (notebooks 01–03, `src/data.py`, `features.py`, `models.py`, `anomalies.py`, `zones.py`); final model in notebook 03 |
| Marius Calves | prediction band (notebook `04_prediction_interval`, `src/intervals.py`), Prophet comparison (notebook 05) |
| linneaalindell, joelbaum123 | model search: seven model types, month-by-month check, final settings (notebook `04_model_search`) |
| Hector D, Edin Avdic, Inge Haan, Viktor Kalinowski | Streamlit dashboard (`dashboard/`; skeleton in PR #5), presentation storyline and slides |
| AmelieBuysse1 | backlog, Sprint 2 report, dashboard sketch, Jira link (`docs/reports/`); severity by € and duration with calibration (EXP-12, `src/calibrate_severity.py`, `tests/test_severity.py`), business case, assumptions register, deployment plan, backlog coverage, model card, this status page; external-data builder `src/build_external.py` |

## Workstreams

| Workstream | Status | Evidence | Still open |
|---|---|---|---|
| Planning & backlog | 🟢 | `docs/reports/*.docx`, Jira, [backlog coverage](BACKLOG_COVERAGE.md) | – |
| Data cleaning | 🟢 | `src/clean_zones.py` (rules R1–R12 + X1, a reason code for every empty cell), `data/zone_*_hourly.*` with a CLEANING_LOG sheet | – |
| Timestamps & resampling | 🟢 | UTC → Madrid (`src/check_utc.py`), minute → hour for 2025 with a `low_coverage` flag (R11) in `src/clean_zones.py` | UTC to be confirmed by the professor |
| External data | 🟢 | weather, calendar, OMIE price, hourly grid CO₂ in `data/external/external_hourly.parquet` (`src/build_external.py`) | the ESIOS CO₂ download needs a personal token: the hourly values are committed, the download script is not |
| Reproducible from raw | 🟢 | `clean_zones.py` → `build_external.py` → `build_zone_files.py` rebuilds the committed zone files (checked 29 Nov); 41 `pytest` checks | – |
| EDA & profiles | 🟢 | `notebooks/01_eda.ipynb`, `reports/figures/eda_*.png` | – |
| Baselines and ML forecasting | 🟢 | notebooks 02 and `04_model_search`: baselines, Ridge, seven model types, final LightGBM; 2025 out-of-time check; [model card](MODEL_CARD.md) | hourly accuracy below the ASHRAE target (stated) |
| Prediction band | 🟢 | notebook `04_prediction_interval`, `src/intervals.py`, `reports/interval_bands.parquet` | alerts still use the residual threshold, not the band |
| Anomalies, € / CO₂, severity | 🟢 | notebook 03, `src/anomalies.py`, `params.yaml`, `reports/anomaly_events.csv`, `savings_summary.csv`, EXP-12 | – |
| Business value | 🟢 | [business case](BUSINESS_CASE.md), [assumptions register](ASSUMPTIONS_REGISTER.md), [deployment plan](DEPLOYMENT_PLAN.md) | sponsor decisions (business case §12) |
| Dashboard | 🟢 | `dashboard/`: 10 pages incl. live demo, alerts with feedback, action planner, user guide | usability test with 3 people outside the team (Q3) |
| Documentation | 🟢 | MkDocs site (`mkdocs.yml`, Read the Docs), [experiment log](EXPERIMENT_LOG.md) EXP-01 to EXP-14 | – |

## Cleaning traps — checked

| Trap | Status | Evidence |
|---|---|---|
| `Ea`/`Er` cumulative counters with resets | Handled by using `W` instead: in Regime A, median(ΔEa / W) = 1.00, so W = Wh per hour | `src/clean_zones.py`, `src/clean.py` |
| Sampling frequency change | Handled: 2025 minute readings averaged per hour; hours with fewer than 30 readings flagged (`low_coverage`, R11) | `src/clean_zones.py` |
| Lum/Hum/Temp/Pres = 0 means missing | Handled when all read 0 together (R9) and for temperatures outside 0–45 °C (R10) | `src/clean_zones.py` |
| Reversed meter | NW emergency lighting 97.7 % negative: sign flipped (R4, 24,230 values); level drops below 3 W emptied (X1) | CLEANING_LOG sheet of the NW zone file |
| Duplicates, gaps, DST | Handled: full hourly grid, UTC → Madrid, 0 duplicates (tested) | `tests/test_zones.py`, `tests/test_dataset.py` |
| COVID lockdown 2020 | Flag `is_covid_lockdown` (≤ 2020-06-21); left out of training | `src/build_zone_files.py`, `src/zones.py` |
| 2.5-year gap (Mar 2023 – Aug 2025) | In the raw files themselves, not a cleaning error; lags never cross it | `src/features.py`, `tests/test_features.py` |

## Still open

- **Calendar (KAN-56):** the Christmas break (until 6 Jan) and the whole-August closure look wrong in places (NW Plugs shows a
  working day on 2 Jan 2023; SE Lighting is used on weekdays in August 2025). Fix the dates in `src/build_zone_files.py` /
  `src/build_calendar.py`, then re-run notebooks 02–03 and `src/calibrate_severity.py`.
- **Sponsor decisions:** definition of "closed", tariff and VAT, CO₂ method, NW night lighting (business case §12).
- **Usability test** with 3 people outside the team (Q3), and page load times (Q4).
- **Duplicates in `data/archive/`:** the data team to confirm which copy is final, then delete the rest.
- **Release:** tag the version handed in on Moodle (14 Dec).

## Ideas taken from other groups (public repos, ideas only, no code copied)
- Dataset manifest with SHA-256 and versioned file name — G2 (`Storey1_hourly_v1.2_META.json`).
- pytest checks on the data and models — G2 (`tests/`).
- CV(RMSE) / ASHRAE Guideline 14 as an extra metric — G3 (`team_b_eval.py`); our `model_test.py` already used it.
- Experiment logbook — G3 (`EXPERIMENT_LOGBOOK.md`).
