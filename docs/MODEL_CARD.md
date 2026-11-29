# Model card: expected electricity use per circuit, CeDInt Storey 1 (KAN-162 · backlog F3.3)

**Status:** 29 November 2026. Describes the model behind the alerts and the "Expected vs actual" page.
All figures come from files in this repository; the experiment numbers (EXP-nn) point to the
[experiment log](EXPERIMENT_LOG.md), where every setting and result is written down.

## 1. What the model does

| | |
|---|---|
| Predicts | the energy each circuit will use in one hour (kWh per hour = average W of the hour / 1,000) |
| Horizon | one day ahead: every input is at least 24 hours old |
| Circuits | 9 focus circuits of Storey 1: Plugs & Sockets in NE, NW, SE, SW; Lighting in NW, SE, SW; HVAC in NW, SE |
| Model | one LightGBM regressor per circuit, all with the same settings (`reports/final_model_settings.json`: 37 leaves, learning rate 0.0118, 691 trees, min_child_samples 97, subsample 0.68, colsample_bytree 0.83) |
| Used for | the **expected** line of the dashboard and the **alerts** (signal 1): an hour is flagged when the actual use is far above the expected use (EXP-06) |
| Not used for | the savings potential in € and CO₂: that is signal 2, use above standby while the building is closed, which needs no model |
| Code | `src/features.py`, `src/models.py`, `src/anomalies.py`; notebooks 02 (first models), 04_model_search (choice of model and settings), 03 (alerts) |

## 2. Inputs

| Group | Inputs | Source |
|---|---|---|
| Calendar | hour, weekday, working day, holiday, break, August closure, day of the year (sine and cosine) | UPM and Madrid calendar (`src/build_calendar.py`) |
| Weather | outdoor temperature, heating degrees (below 15 °C), cooling degrees (above 24 °C), solar radiation, humidity | Open-Meteo archive (`src/download_weather.py`) |
| Past use of the same circuit | use 24 h, 48 h, 1 week and 2 weeks before; mean of the same hour over the last 7 days | the cleaned zone files |

**Leakage rules** (checked by `tests/test_features.py`): every past value is at least 24 h old; lags are computed inside each
data period, never across the 2023–25 gap; no indoor sensor and no measurement of the same hour is used.

## 3. Data and split

| Period | Dates (local time) | Role |
|---|---|---|
| Training | 22 Jun 2020 – 31 Aug 2022 | fit the models (COVID lockdown before 22 Jun 2020 left out) |
| Validation | 1 Sep – 31 Dec 2022 | choose model type and settings |
| Test | 1 Jan – 28 Feb 2023 | scored once, at the end |
| 2025 check | 18 Aug – 13 Oct 2025 | out-of-time check after a 2.5-year gap; minute readings averaged per hour |

Data: the four cleaned zone files (`data/zone_*_hourly.parquet`), 26,830 hours, rebuilt from the raw Excel files by
`src/clean_zones.py` → `src/build_external.py` → `src/build_zone_files.py`. Hours with a missing or discarded value are
left out of training and scoring; nothing is filled in.

## 4. How the model was chosen

- **Ladder** (EXP-03): three simple baselines (last week, median of the last 4 weeks, average profile), then Ridge, then LightGBM.
- **Model search** (EXP-13, notebook `04_model_search`): seven model types (random forest, decision tree, neural network, LightGBM,
  linear regression, Ridge, Lasso) with four sets of inputs. On one validation period random forest and a decision tree looked best.
  A month-by-month check (for each of 15 months, train on everything before it and predict that month) reversed that:

  | NW Plugs & Sockets, Sep 2021 – Dec 2022 | Average error (kWh per hour) | Months won |
  |---|---|---|
  | **LightGBM** | **0.570** | **9 of 15** |
  | Neural network | 0.572 | |
  | Random forest | 0.579 | |
  | Linear regression | 0.595 | |
  | Decision tree | 0.601 | 0 |
  | Baseline: 4-week median | 0.725 | 0 |

- **Prophet** (EXP-11): best on none of the 9 circuits in any period; it has no memory of recent use and drifts after the data gap.
- **Settings:** one shared set of LightGBM settings is as accurate as nine sets chosen per circuit (0.117 vs 0.120 kWh per hour
  over 15 months, 9 circuits), and simpler (EXP-13).
- **Why not 1 hour ahead:** a model that sees the last hour is about twice as accurate, but it gets used to a heater left on and
  stops warning. A model that only knows yesterday keeps warning (EXP-13, step 3).

## 5. Performance

Mean absolute error, kWh per hour, average over the 9 circuits (EXP-13, step 7). For the test the model is trained on
training + validation; for 2025 on everything up to February 2023.

| | Test, Jan – Feb 2023 (used once) | 2025 check, Aug – Oct |
|---|---|---|
| **Final model** | **0.181** | **0.049** |
| Baseline: 4-week median | 0.208 | 0.061 |
| Improvement | 13 % | about 20 % |

- Per circuit on the test months, the model beats the baseline on 5 of 9 circuits and ties on SW Lighting (0.207 vs 0.206);
  the baseline is slightly better on the three small, regular SE circuits (by at most 0.007 kWh per hour).
- NW Plugs & Sockets, the circuit with most of the waste: 0.976 vs 1.051 kWh per hour on the test months.
- **Bias:** the model predicts 12–18 % below the actual use on average, on purpose: it predicts the median, so rare peaks
  (the waste we look for) do not pull the expected value up. Alarm thresholds are measured from each circuit's own typical miss,
  so this does not cause extra alerts.
- **ASHRAE Guideline 14** (CV(RMSE) ≤ 30 %, NMBE within ±10 % for hourly models): **not met hour by hour on most circuits**
  (NW Plugs & Sockets: CV(RMSE) 51.6 % on the test months, notebook 02). People switch heaters and lights by hand, which no model can
  foresee hour by hour. Daily and event totals are the reliable view; the deployment plan monitors the model against its own
  starting level instead of the ASHRAE target.

## 6. Uncertainty: the 90 % band

Quantile LightGBM (5 % and 95 %) with a rolling 28-day conformal widening (EXP-10, `src/intervals.py`). Share of real hours inside
the band, average over the 9 circuits: **89 %** on the test months and **89 %** in 2025 (target 90 %). Lowest on NW HVAC and
SE Plugs (≈ 84–85 % on the test months). Shown on the dashboard for the test months and 2025 (`reports/interval_bands.parquet`).

## 7. From expected use to alerts

| Step | Rule | Where |
|---|---|---|
| Flag an hour | actual − expected above median + k × MAD of that circuit and hour type (working hours or closed) | EXP-06, `reports/anomaly_k.json` |
| Choose k | per circuit, the smallest k that gives at most about one event per week over the whole history | EXP-06 |
| Event | flagged hours that follow each other; at least 2 hours and 0.5 kWh above expected | `params.yaml` → `anomaly` |
| Severity | € 0.25 / € 1.00 per event, one level up for events of 24 h or more | EXP-12, `params.yaml` → `severity` |
| Expected values for 2020–23 | cross-fitting: each calendar quarter predicted by a model trained on the other quarters | notebook 03 |

**Detection test** (EXP-07, EXP-08, EXP-14): no real waste was ever labelled, so fake "forgotten devices" were hidden in closed
hours. **100 % found on 7 of 9 circuits**, with about one alert per circuit per week. NW Plugs & Sockets finds 30 % of 1 kW loads
and 92 % of 2 kW loads; NW Lighting 15 % of 300 W loads: their normal use swings more than one forgotten device. Signal 2
(use above standby while closed) covers that waste.

## 8. Intended use and limits

- **For:** the building manager, to see where and when Storey 1 uses more than normal and what to check first; the technician,
  to tell a real problem from a broken meter (data errors never get € or CO₂).
- **Not for:** billing, controlling the building (the tool only advises, read-only), or judging people.
- **Limits:**
  - no confirmed waste labels yet: the dashboard's feedback buttons (handled, false alarm, data error) will create them;
  - the UPM closure dates (Christmas break, August) look wrong in places (KAN-56), which affects some alerts;
  - in 2025 SE Lighting and SE HVAC are used differently than in 2020–23: retrain on recent data before going live;
  - one floor, 2020–23 plus three months of 2025: the 2.5-year gap means no full recent year.
- **Privacy:** no personal data; presence only as a zone share, and not used by the model.

## 9. Maintenance

Retrain when the weekly error per circuit is worse than at hand-over for two weeks in a row, after the calendar fix,
and when more 2025 data arrive. Re-run notebook 03 and `python src/calibrate_severity.py` afterwards; `pytest` fails if
`reports/anomaly_events.csv` no longer matches the severity rule. Details in the [deployment plan](DEPLOYMENT_PLAN.md), sections 5–6.
