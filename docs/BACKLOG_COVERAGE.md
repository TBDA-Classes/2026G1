# Backlog coverage: every backlog item, its evidence and what is left (KAN-8)

**Status on 29 November 2026**, the day before the final presentation (30 Nov); Moodle release 14 Dec.
Checks every item of the Product Backlog (`docs/reports/TBDA1_Product_Backlog_Updated (1).docx`, 23 stories and
8 quality requirements) against what is really in the repository on `main`.
First version: 15 November 2026, when most features were still on open branches; their work is now on `main`.
Use it as the traceability table for the final report.

**Legend:** ✅ done on `main` · 🟡 partly done · ⬜ not started · ⏸ on hold

## Summary

| Theme | ✅ | 🟡 | ⬜ | ⏸ |
|---|---|---|---|---|
| F1 See where and when energy is used (4) | 4 | – | – | – |
| F2 Trust the data (2) | 1 | 1 | – | – |
| F3 Know what consumption is normal (3) | 3 | – | – | – |
| F4 Detect waste and anomalies (5) | 2 | 2 | 1 | – |
| F5 Value and prioritise (3) | 3 | – | – | – |
| F6 Decide, deploy and share (6) | 3 | – | 1 | 2 |
| Quality requirements Q1–Q8 (8) | 4 | 3 | 1 | – |

**Reading:** the analysis and the product are done and on `main`: data from the raw files, models, detection,
€ and CO₂, severity, dashboard with a live demo, business case and deployment plan. What is left needs people outside
the code: the sponsor's decisions, a usability test, and the calendar dates.

## F1. See where and when energy is used

| ID | Story | Status | Evidence | Gap | Jira |
|---|---|---|---|---|---|
| F1.1 | Out-of-hours overview per zone × load type | ✅ | `reports/offhours_waste_daily.csv`, `savings_summary.csv` (notebook 03); dashboard page "Off-hours use", which also compares the team definition of closed (nights 22–06) with the backlog one (outside Mon–Fri 08–20) | the sponsor to choose one definition (register A6); opening hours are set in `src/data.py`, not yet in `params.yaml` | KAN-15, 122, 125, 127, 128 |
| F1.2 | Consumption explorer with shared filters | ✅ | dashboard sidebar filters (month, zone, load type) apply to every page; data 2020–23 and 2025; the data run from the raw files (`src/clean_zones.py` → `build_external.py` → `build_zone_files.py`) | – | KAN-11, 123, 118, 119, 140, 25 |
| F1.3 | Floor map coloured by waste | ✅ | `ui.floor_map` on the Overview page; clicking a zone filters every page | schematic plan; the real plan is in `docs/building/proyectoedificio-planta-1.svg` | KAN-157 |
| F1.4 | Day × hour heatmap | ✅ | weekday × hour heatmap on "Off-hours use", with the working hours framed; chronic-waste heatmap per circuit and month; `anom_03_chronic_heatmap.png` | – | KAN-139 |

## F2. Trust the data

| ID | Story | Status | Evidence | Gap | Jira |
|---|---|---|---|---|---|
| F2.1 | Data reliability per zone, load and month | ✅ | cleaning rules with a reason code for every empty cell (`src/clean_zones.py`); CLEANING_LOG sheet in every zone file; frozen dataset + `MANIFEST.json`; `tests/test_zones.py`, `test_dataset.py`; "Data quality" page with monthly coverage, and a coverage badge on every page | – | KAN-12, 13, 154 |
| F2.2 | Data errors as a separate alert type | 🟡 | bad hours are empty, so they never get € or CO₂; the technician can mark an alert "Data error" | no automatic data-error list yet (dead meter, flat line, reset) | KAN-148 |

## F3. Know what consumption is normal

| ID | Story | Status | Evidence | Gap | Jira |
|---|---|---|---|---|---|
| F3.1 | Expected vs actual consumption | ✅ | baselines B1–B3 and models in `src/models.py`, notebooks 02 and `04_model_search`, `reports/model_comparison.csv` (EXP-03, EXP-13); "Expected vs actual" page with a model selector | – | KAN-18, 126, 26 |
| F3.2 | Weather- and calendar-aware expectation | ✅ | LightGBM with Open-Meteo weather and the UPM calendar; time-based split; beats the 4-week-median baseline by 13 % on the test months and about 20 % on 2025 (EXP-13) | calendar dates to fix (KAN-56), then re-run | KAN-14, 124, 133, 17, 19, 20 |
| F3.3 | Model compared with alternatives, model card | ✅ | seven model types on four input sets with a month-by-month check (EXP-13), Prophet (EXP-11), 90 % band (EXP-10); [model card](MODEL_CARD.md), shown on the dashboard's Method page | – | KAN-146, 162 |

## F4. Detect waste and anomalies

| ID | Story | Status | Evidence | Gap | Jira |
|---|---|---|---|---|---|
| F4.1 | Out-of-hours waste alerts | 🟡 | events (signal 1) and chronic off-hours waste (signal 2) in `src/anomalies.py`, notebook 03; each event has zone, load, start, end, excess kWh; top events checked by hand (EXP-09); no alert on bad-data hours | **waste definition not yet approved by the sponsor** (business case §12); no catalogue of known events | KAN-10, 16, 22, 137, 24 |
| F4.2 | Alert list and detail | ✅ | one table `reports/anomaly_events.csv`; "Alerts" page with filters by zone, load, severity, status, and a detail view with the reason, actual vs expected and outdoor temperature | chronic waste is shown per day, not as alerts | KAN-135, 149, 141, 166 |
| F4.3 | Abnormal-use alerts from a prediction interval | 🟡 | 90 % band with rolling conformal widening, 89 % coverage on test and 2025 (EXP-10, `src/intervals.py`), shown on "Expected vs actual"; alerts use a robust residual threshold (EXP-06) | decide whether alerts switch to the band | KAN-144, 145, 163 |
| F4.4 | Mark an alert handled / false alarm / data error | ✅ | status saved with its date in `dashboard/data/alert_status.csv` | thresholds not yet tuned with the feedback (needs real use) | KAN-161, 150 |
| F4.5 | Weekly e-mail with the most severe alerts | ⬜ | – | planned in the deployment plan, option B | – |

## F5. Value and prioritise

| ID | Story | Status | Evidence | Gap | Jira |
|---|---|---|---|---|---|
| F5.1 | € and kg CO₂ per alert, totals per day, month, zone | ✅ | `value()` in `src/anomalies.py`: hourly OMIE price and all-in price, hourly CO₂ intensity of the grid (Red Eléctrica); totals in `offhours_waste_daily.csv` and `savings_summary.csv`; sources in `params.yaml` and the [assumptions register](ASSUMPTIONS_REGISTER.md) | CO₂ method to approve by the sponsor (A15) | KAN-134, 23 |
| F5.2 | Severity levels | ✅ | € + duration rule, calibrated on the 1,131 real events: ≈ 1.7 High a week cover 63 % of the € (EXP-12); `params.yaml` → `severity`; `rank_alerts()`; `tests/test_severity.py` | sponsor to approve | KAN-152 |
| F5.3 | Monthly and yearly savings report with export | ✅ | `reports/savings_summary.csv`; "Savings report" page with Markdown and CSV download, PDF via the browser | – | KAN-155, 156, 168 |

## F6. Decide, deploy and share

| ID | Story | Status | Evidence | Gap | Jira |
|---|---|---|---|---|---|
| F6.1 | Business case | ✅ | [`BUSINESS_CASE.md`](BUSINESS_CASE.md): measured potential 6.1–7.2 MWh, € 860–1,020 (all-in), 0.8 t CO₂ a year; SDGs and EELISA; success KPIs; reconciliation with Sprint 2 | KPIs to agree with the sponsor | KAN-131, 132, 136, 153 |
| F6.2 | Deployment plan | ✅ | [`DEPLOYMENT_PLAN.md`](DEPLOYMENT_PLAN.md): options A/B/C, data connection, hosting, retraining, monitoring, costs, roles | – | KAN-159 |
| F6.3 | Demo mode (replay as if live) | ✅ | "Live demo" page: 2025 replayed hour by hour, alerts appear as they happen | – | KAN-167 |
| F6.4 | Demo video | ⬜ | – | after the demo mode | KAN-165 |
| F6.5 | Floors 2 and 3 | ⏸ | – | waiting for data exports | – |
| F6.6 | Alerts from the live IoT platform | ⏸ | deployment plan, option C | depends on the sponsor's decision | – |

## Quality requirements

| ID | Requirement | Status | Evidence | Gap |
|---|---|---|---|---|
| Q1 | Reproducible and auditable | ✅ | the zone files rebuild from the raw Excel files (`clean_zones.py` → `build_external.py` → `build_zone_files.py`, checked 29 Nov); frozen dataset with SHA-256 manifest; 41 `pytest` checks; experiment log EXP-01 to EXP-14; MkDocs site | – |
| Q2 | Transparent numbers | ✅ | every parameter in `params.yaml` with its source; [assumptions register](ASSUMPTIONS_REGISTER.md), linked from the dashboard | – |
| Q3 | Usable without data-science knowledge | 🟡 | user guide page with a usability-test script; plain-language reasons on every alert | **test with 3 people outside the team** not done |
| Q4 | Pages load in under 3 s | ⬜ | – | not measured |
| Q5 | Configurable in one file | 🟡 | price, CO₂ method and factors, alert and severity thresholds in `params.yaml`; the dashboard reads the night hours from it | `src/data.py` and `src/zones.py` still set the night hours in code |
| Q6 | User documentation | ✅ | user guide page in the dashboard, `dashboard/INSTALL_EN.md`, `INSTALL_FR.md`, "Method & model card" page | – |
| Q7 | Privacy and safe access | ✅ | no personal data; presence only as a zone share; read-only design (deployment plan §7) | – |
| Q8 | Forecast accuracy | 🟡 | MAE, CV(RMSE), NMBE on unseen test months and on 2025 (EXP-03, EXP-05, EXP-13); [model card](MODEL_CARD.md) | hourly CV(RMSE) above the ASHRAE 30 % target on most circuits (people switch loads by hand); stated in the docs |

## What is left, in order (for the Moodle release on 14 Dec)

| # | Action | Unlocks | Suggested owner |
|---|---|---|---|
| 1 | Fix the UPM calendar, re-run notebooks 02–03 and `src/calibrate_severity.py` | F3.2, F4.1, correct numbers | KAN-56 owner |
| 2 | Ask the sponsor the open decisions (business case §12) | F4.1, F5.1, F5.2, F6.1 | product owner contact |
| 3 | Usability test with 3 people outside the team; measure page load times | Q3, Q4 | dashboard team + scrum masters |
| 4 | Read the night hours from `params.yaml` in `src/data.py` and `src/zones.py` | Q5 | modelling team |
| 5 | Data-error list (dead meter, flat line, reset) | F2.2 | data team |
| 6 | Confirm the final copies in `data/archive/` and delete the duplicates; tag the release | Q1 | data team, scrum masters |
