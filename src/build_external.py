"""
TBDA Group 1 - Storey 1: one hourly table with everything that comes from OUTSIDE the building
(weather, public holidays, electricity price, CO2 of the grid). Input of src/build_zone_files.py.

Reads   data/weather_hourly.parquet                    weather, Open-Meteo archive    (src/download_weather.py)
          or, if that file is not there, the weather columns of data/clean_hourly_plus_external.parquet
          (src/merge_external.py: the same Open-Meteo values, already joined to the 26,830 hours)
        data/calendar_daily.parquet                    holidays and Holy Week, per local day (src/build_calendar.py)
        data/prices_co2_hourly.parquet                 day-ahead price OMIE, EUR/MWh (src/download_price_omie.py)
        data/external/co2_intensity_hourly.parquet     CO2 of the Spanish peninsular grid, g/kWh, hourly
                                                       (Red Electrica ESIOS indicator 10355, see the note below)
Writes  data/external/external_hourly.parquet          one row per UTC hour of the building grid:
        timestamp_utc, wx_* (8 columns), is_holiday, holiday_name, is_holy_week, price_eur_mwh, co2_intensity_g_kwh

Note on CO2: the script that downloaded the ESIOS indicator is not in the repository (ESIOS needs a personal API
token). data/external/co2_intensity_hourly.parquet keeps the hourly values that the data-cleaning group used in the
zone files (24 Nov 2026), so the zone files can be rebuilt from the raw files without the token.
To refresh it, download indicator 10355 (hourly, peninsular) and save it with the same two columns.

Nothing is filled or interpolated: the script stops if a source does not cover an hour of the building grid.

Run (project root):   python src/build_external.py
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
EXT_DIR = DATA / "external"
OUT = EXT_DIR / "external_hourly.parquet"

WX_COLS = ["wx_temp_c", "wx_feels_like_c", "wx_humidity_pct", "wx_precip_mm", "wx_cloud_pct", "wx_wind_ms",
           "wx_solar_wm2", "wx_pressure_hpa"]
CAL_COLS = ["is_holiday", "holiday_name", "is_holy_week"]
INT_COLS = ["wx_humidity_pct", "wx_cloud_pct", "wx_solar_wm2"]


def building_grid() -> pd.Series:
    """The UTC hours of the building data (the same 26,830 hours for every zone)."""
    zones = DATA / "zones" / "hourly_NE.parquet"            # written by src/clean_zones.py
    if zones.exists():
        ts = pd.read_parquet(zones, columns=["timestamp_utc"])["timestamp_utc"]
    else:
        ts = pd.read_parquet(DATA / "clean_hourly_wide.parquet", columns=["timestamp_utc"])["timestamp_utc"]
    return pd.Series(pd.to_datetime(ts).sort_values().unique(), name="timestamp_utc")


def weather() -> pd.DataFrame:
    f = DATA / "weather_hourly.parquet"
    src = f if f.exists() else DATA / "clean_hourly_plus_external.parquet"
    wx = pd.read_parquet(src, columns=["timestamp_utc"] + WX_COLS)
    print(f"weather  : {src.relative_to(ROOT)}")
    return wx.drop_duplicates("timestamp_utc").set_index("timestamp_utc")


def calendar(local_day: pd.Series) -> pd.DataFrame:
    cal = pd.read_parquet(DATA / "calendar_daily.parquet", columns=["date_local"] + CAL_COLS)
    cal["date_local"] = pd.to_datetime(cal["date_local"]).dt.normalize()
    cal["holiday_name"] = cal["holiday_name"].replace("", pd.NA)   # no holiday = empty, not an empty string
    out = cal.set_index("date_local").reindex(local_day.to_numpy())
    out.index = local_day.index
    return out


def main():
    grid = building_grid()
    local = (grid.dt.tz_localize("UTC").dt.tz_convert("Europe/Madrid").dt.tz_localize(None))
    ext = pd.DataFrame({"timestamp_utc": grid})

    wx = weather().reindex(grid.to_numpy())
    for c in WX_COLS:                                        # column by column: keeps the source types (int or float)
        ext[c] = wx[c].to_numpy()
    for c in INT_COLS:                                       # Open-Meteo gives whole numbers for these
        if (ext[c].dropna() % 1 == 0).all():
            ext[c] = ext[c].astype("int64")

    cal = calendar(local.dt.normalize())
    for c in CAL_COLS:
        ext[c] = cal[c].to_numpy()

    price = pd.read_parquet(DATA / "prices_co2_hourly.parquet", columns=["timestamp_utc", "price_eur_mwh"])
    ext["price_eur_mwh"] = price.set_index("timestamp_utc")["price_eur_mwh"].reindex(grid.to_numpy()).to_numpy()

    co2 = pd.read_parquet(EXT_DIR / "co2_intensity_hourly.parquet")
    ext["co2_intensity_g_kwh"] = co2.set_index("timestamp_utc")["co2_intensity_g_kwh"].reindex(grid.to_numpy()).to_numpy()

    must = WX_COLS + ["is_holiday", "is_holy_week", "price_eur_mwh", "co2_intensity_g_kwh"]
    missing = ext[must].isna().sum()
    if missing.any():
        raise SystemExit(f"external data does not cover every hour of the building grid:\n{missing[missing > 0]}")
    ext["is_holiday"] = ext["is_holiday"].astype(bool)
    ext["is_holy_week"] = ext["is_holy_week"].astype(bool)

    EXT_DIR.mkdir(parents=True, exist_ok=True)
    ext.to_parquet(OUT, index=False)
    print(f"saved    : {OUT.relative_to(ROOT)}  {ext.shape[0]:,} hours x {ext.shape[1]} columns")


if __name__ == "__main__":
    main()
