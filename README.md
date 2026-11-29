# CeDInt Storey 1 — Energy waste & anomaly detection (TBDA 2026, Group 1)

Predict the **expected** hourly electricity use of every zone × circuit on Storey 1 of the CeDInt building (UPM),
flag hours that use much more than expected (lights, plugs or HVAC on at night, at weekends, on holidays),
and put a € and CO₂ figure on each event. Method: CRISP-DM in Scrum sprints. Jira: see `docs/reports/Link to jira`.

What is done and what is open: [docs/STATUS_AUDIT.md](docs/STATUS_AUDIT.md) and [docs/BACKLOG_COVERAGE.md](docs/BACKLOG_COVERAGE.md).
Modelling summary: [docs/modelling.md](docs/modelling.md). 

## Documentation

| Document | Content |
|---|---|
| [Methodology](docs/METHODOLOGY.md) | CRISP-DM in Scrum sprints, and a short description of the data |
| [Data dictionary](docs/DATA_DICTIONARY.md) | every column of the modelling dataset: meaning, unit, source |
| [Pipeline, cleaning and detection](docs/PIPELINE_MODEL_DETECTION.md) | every cleaning decision, the model and the alert rules, with reasons |
| [Experiment log](docs/EXPERIMENT_LOG.md) | every modelling experiment with settings, results and decisions |
| [Model card](docs/MODEL_CARD.md) | the final model: inputs, split, how it was chosen, accuracy, band, alerts, limits |
| [Business case](docs/BUSINESS_CASE.md) | measured savings potential in kWh, € and CO₂, what to fix first, costs, KPIs, decisions for the sponsor |
| [Assumptions register](docs/ASSUMPTIONS_REGISTER.md) | every price, factor and rule behind the numbers: value, source, status, effect if it changes |
| [Deployment plan](docs/DEPLOYMENT_PLAN.md) | how the tool would run on CeDInt's live data: options, retraining, monitoring, costs, roles |
| [Backlog coverage](docs/BACKLOG_COVERAGE.md) | every backlog item with its evidence in the repo and what is left |
| [Presentation storyline](docs/reports/PRESENTATION_STORYLINE.md) | plan for the final presentation (draft) |

## Notebooks (read in this order)

| Notebook | Question |
|---|---|
| `notebooks/01_eda.ipynb` | What drives the electricity use of each circuit? → decisions for modelling |
| `notebooks/02_models.ipynb` | How well can we predict the expected use? Baselines vs Ridge vs LightGBM, time split, leakage checks |
| `notebooks/03_anomalies_and_savings.ipynb` | Which hours/events are waste, how sure are we (synthetic test), and what is it worth in € and CO₂? |
| `notebooks/04_prediction_interval.ipynb` | How sure is the expected value? A 90 % band per circuit (quantile LightGBM + conformal calibration) |
| `notebooks/05_prophet_comparison.ipynb` | Is LightGBM better than the classic Prophet model? (same hours, same split) |
| `notebooks/04_model_search.ipynb` | Can other model types, inputs or settings do better? 7 model types, month-by-month check, horizon and training window → final LightGBM settings (`reports/final_model_settings.json`) |

Notebooks 01, 02, 03 and `04_model_search` read the cleaned zone files of the data-cleaning group (`data/zone_*_hourly.parquet`), joined into one table by `load_zones()` in `src/zones.py`. `04_prediction_interval` and `05_prophet_comparison` still read the frozen dataset `data/processed/cedint_hourly_v1.parquet` (its circuit values are identical to the zone files). Two notebooks share the number 04 because they were written in parallel; reusable code is in `src/` (`data.py`, `zones.py`, `features.py`, `models.py`, `anomalies.py`, `intervals.py`, `prophet_compare.py`),
parameters for € / CO₂ / alarm thresholds in `params.yaml`. Notebook 03 uses the final LightGBM settings of `04_model_search` (`reports/final_model_settings.json`, the same for every circuit) and the hourly CO₂ intensity of the zone files (Red Eléctrica ESIOS 10355).
Jupyter kernel: the project venv (`python -m ipykernel install --user --name tbda`).

## Repository layout

```
data/
  raw/                  4 original exports Storey1_{NE,NW,SE,SW}_report_by_device.xlsx (never changed)
  zone_*_hourly.*       the cleaned zone files the notebooks and the dashboard read (parquet + Excel with reason colours)
  external/             weather, holidays, price and CO2 per hour (input of src/build_zone_files.py)
  *.parquet / *.csv     earlier pipeline outputs (clean hourly table, calendar, prices, merged table)
  processed/            FROZEN modelling dataset cedint_hourly_v1.parquet + MANIFEST.json (notebooks 04_prediction_interval, 05)
  archive/              duplicate uploads, kept until the group confirms which copy is final
src/                    all pipeline and model code (run order below)
tests/                  pytest checks: dataset, zone files, external data, features, alerts, severity, prediction band
notebooks/              01 EDA, 02 models, 03 anomalies & savings, 04 prediction interval, 04 model search, 05 Prophet
reports/                model results, anomaly events, savings, severity calibration, figures (dashboard inputs)
dashboard/              Streamlit dashboard (see dashboard/README.md)
params.yaml             prices, CO2 method and factors, alarm and severity settings (with sources)
docs/                   documentation site (MkDocs); reports/ (backlog, sprint reports), building/ (floor plans)
```

## Reproduce

```bash
python -m venv .venv            # keep the venv outside OneDrive if possible
pip install -r requirements.txt

# 1. Data: from the 4 raw Excel files to the cleaned zone files (about 1 minute)
python src/clean_zones.py       # cleaning rules R1-R12 + X1 with reason codes -> data/zones/, out/cleaning_log.csv
python src/build_external.py    # weather, holidays, OMIE price, grid CO2 per hour -> data/external/external_hourly.parquet
python src/build_zone_files.py  # -> data/zone_{NE,NW,SE,SW}_hourly.parquet / _empty_reasons.parquet / .xlsx
pytest                          # 2. checks (dataset, zone files, external data, features, alerts, severity)

# 3. Analysis: run the notebooks in this order (Jupyter, or: jupyter nbconvert --execute --inplace <notebook>)
#    01_eda -> 02_models -> 04_model_search -> 03_anomalies_and_savings (writes reports/ for the dashboard)
#    04_prediction_interval and 05_prophet_comparison are independent
python src/calibrate_severity.py   # 4. severity thresholds on the new alerts (EXP-12)

# 5. Dashboard
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

Rebuilding step 1 gives the same zone files as the ones committed (checked on 29 Nov 2026; floats equal to 1e-9).
The external inputs of step 1 were downloaded once and are committed: weather (`src/download_weather.py`, Open-Meteo),
calendar (`src/build_calendar.py`), OMIE prices (`src/download_price_omie.py`) and the hourly CO₂ of the grid
(`data/external/co2_intensity_hourly.parquet`, Red Eléctrica ESIOS indicator 10355; the download needs a personal ESIOS token).
The older first pipeline (`save_parquet.py` → `clean.py` → `merge_external.py` → `freeze_dataset.py`) built the frozen dataset
`data/processed/cedint_hourly_v1.parquet`; its circuit values are identical to the zone files.
`src/check_utc.py` shows that the raw timestamps are UTC (light sensors vs. sun position).

## Data in one paragraph

Hourly readings from **2020-04-02 to 2023-02-28** (Regime A) and minute readings aggregated to hourly from
**2025-08-18 to 2025-10-13** (Regime B). There is **no data between March 2023 and August 2025** in the source files.
Energy per hour = mean power `W` of that hour (checked against the `Ea` counter: median ratio 1.00), which avoids
the counter resets in `Ea`. 16 circuits are kept; see `data/processed/MANIFEST.json` for columns, units and rules.
