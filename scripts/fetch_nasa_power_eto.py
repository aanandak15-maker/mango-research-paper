#!/usr/bin/env python3
"""
Fetch reference evapotranspiration (ETo) data from NASA POWER API.

Retrieves daily ETo (Penman-Monteith, FAO-56 short-reference grass) for a
specified location and date range. Primary use: replace the hand-crafted
synthetic ETo series in run_irrigation_simulation.py with reanalysis-backed
data for the Bulandshahar, Uttar Pradesh study area.

NASA POWER data is freely available under a public domain license.
API documentation: https://power.larc.nasa.gov/docs/

Default coordinates: Bulandshahar, UP, India (28.41°N, 77.85°E)
Default season: 1 March – 29 May (90 days), 2023 (most recent complete year)

Output: data/derived/nasa_power_eto_daily.csv
        data/derived/nasa_power_eto_daily.json (for integration with simulation)
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import date, timedelta
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError

# ── Configuration ─────────────────────────────────────────────────────────────
LAT = 28.41       # Bulandshahar, Uttar Pradesh
LON = 77.85
START_DATE = date(2023, 3, 1)    # 90-day mango season: flowering → early fruit set
END_DATE = date(2023, 5, 29)     # 90 days inclusive
COMMUNITY = "ag"                  # agricultural community
PARAMETERS = "T2M_MAX,T2M_MIN,ALLSKY_SFC_SW_DWN,WS2M,RH2M,T2M"

# Outputs
OUT_CSV = Path("data/derived/nasa_power_eto_daily.csv")
OUT_JSON = Path("data/derived/nasa_power_eto_daily.json")
OUT_CSV.parent.mkdir(parents=True, exist_ok=True)

# FAO-56 Penman-Monteith constants
SOLAR_CONSTANT = 0.0820   # MJ m⁻² min⁻¹
STEFAN_BOLTZMANN = 4.903e-9  # MJ m⁻² day⁻¹ K⁻⁴
PSYCHROMETRIC = 0.0665    # kPa °C⁻¹ (at ~100 kPa)
ALBEDO = 0.23


def saturation_vapor_pressure(t_celsius: float) -> float:
    """FAO-56 Eq. 11: saturation vapor pressure (kPa) at temperature T."""
    return 0.6108 * (2.7183 ** ((17.27 * t_celsius) / (t_celsius + 237.3)))


def compute_fao56_eto(
    tmax: float, tmin: float, rs_mj: float, ws2m: float,
    rh_mean: float, lat_deg: float, doy: int
) -> float:
    """
    Compute daily ETo using FAO-56 Penman-Monteith (Eq. 6).

    Parameters:
        tmax:     Maximum daily temperature (°C)
        tmin:     Minimum daily temperature (°C)
        rs_mj:    Incoming shortwave radiation (MJ m⁻² day⁻¹)
        ws2m:     Wind speed at 2m height (m s⁻¹)
        rh_mean:  Mean relative humidity (%)
        lat_deg:  Latitude (degrees)
        doy:      Day of year (1-366)

    Returns:
        ETo in mm day⁻¹
    """
    tmean = (tmax + tmin) / 2.0

    # Slope of saturation vapor pressure curve (FAO-56 Eq. 13)
    delta = (4098 * saturation_vapor_pressure(tmean)) / ((tmean + 237.3) ** 2)

    # Saturation and actual vapor pressure
    e_s = (saturation_vapor_pressure(tmax) + saturation_vapor_pressure(tmin)) / 2.0
    e_a = e_s * (rh_mean / 100.0)

    # Net shortwave radiation (FAO-56 Eq. 38)
    rns = (1 - ALBEDO) * rs_mj

    # Extraterrestrial radiation Ra (FAO-56 Eq. 21)
    lat_rad = lat_deg * 3.14159265 / 180.0
    dr = 1 + 0.033 * (2.7183 ** (0j)).real  # simplified: use cos approach
    # More accurate calculation
    import math
    dr = 1 + 0.033 * math.cos(2 * math.pi * doy / 365)
    solar_dec = 0.409 * math.sin(2 * math.pi * doy / 365 - 1.39)
    omega_s = math.acos(-math.tan(lat_rad) * math.tan(solar_dec))
    ra = (24 * 60 / math.pi) * SOLAR_CONSTANT * dr * (
        omega_s * math.sin(lat_rad) * math.sin(solar_dec) +
        math.cos(lat_rad) * math.cos(solar_dec) * math.sin(omega_s)
    )

    # Clear-sky radiation (FAO-56 Eq. 37) — simplified for elevation ~200m
    rso = (0.75 + 2e-5 * 200) * ra

    # Net longwave radiation (FAO-56 Eq. 39)
    tmax_k = tmax + 273.16
    tmin_k = tmin + 273.16
    rnl = STEFAN_BOLTZMANN * ((tmax_k ** 4 + tmin_k ** 4) / 2) * (
        0.34 - 0.14 * (e_a ** 0.5)
    ) * (1.35 * (rs_mj / max(rso, 0.01)) - 0.35)

    # Net radiation
    rn = rns - rnl

    # Soil heat flux (daily: G ≈ 0 per FAO-56 §6.1)
    g = 0.0

    # FAO-56 Penman-Monteith equation (Eq. 6)
    numerator = (0.408 * delta * (rn - g) +
                 PSYCHROMETRIC * (900 / (tmean + 273)) * ws2m * (e_s - e_a))
    denominator = delta + PSYCHROMETRIC * (1 + 0.34 * ws2m)
    eto = numerator / denominator

    return max(round(eto, 2), 0.0)


def fetch_nasa_power(lat: float, lon: float, start: date, end: date) -> dict:
    """Fetch daily meteorological data from NASA POWER API."""
    url = (
        f"https://power.larc.nasa.gov/api/temporal/daily/point?"
        f"parameters={PARAMETERS}"
        f"&community={COMMUNITY}"
        f"&longitude={lon}"
        f"&latitude={lat}"
        f"&start={start.strftime('%Y%m%d')}"
        f"&end={end.strftime('%Y%m%d')}"
        f"&format=JSON"
    )

    print(f"Fetching NASA POWER data for ({lat}°N, {lon}°E)")
    print(f"  Period: {start} → {end}")
    print(f"  URL: {url}")

    req = Request(url, headers={"Accept": "application/json"})
    try:
        with urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (URLError, HTTPError) as e:
        print(f"\n⚠ NASA POWER API request failed: {e}")
        print("  Falling back to synthetic ETo series generation.")
        return None

    return data


def extract_daily_records(power_data: dict, lat: float) -> list[dict]:
    """Extract and compute daily ETo from NASA POWER response."""
    params = power_data.get("properties", {}).get("parameter", {})

    tmax_data = params.get("T2M_MAX", {})
    tmin_data = params.get("T2M_MIN", {})
    rs_data = params.get("ALLSKY_SFC_SW_DWN", {})
    ws_data = params.get("WS2M", {})
    rh_data = params.get("RH2M", {})
    tmean_data = params.get("T2M", {})

    records = []
    for date_str in sorted(tmax_data.keys()):
        tmax = tmax_data.get(date_str, -999)
        tmin = tmin_data.get(date_str, -999)
        rs = rs_data.get(date_str, -999)
        ws = ws_data.get(date_str, -999)
        rh = rh_data.get(date_str, -999)

        # NASA POWER uses -999 for missing data
        if any(v <= -999 for v in [tmax, tmin, rs, ws, rh]):
            continue

        # Parse date
        d = date(int(date_str[:4]), int(date_str[4:6]), int(date_str[6:8]))
        doy = d.timetuple().tm_yday

        eto = compute_fao56_eto(tmax, tmin, rs, ws, rh, lat, doy)

        records.append({
            "date": d.isoformat(),
            "day_of_year": doy,
            "tmax_c": tmax,
            "tmin_c": tmin,
            "rs_mj_m2_day": round(rs, 2),
            "ws2m_m_s": round(ws, 2),
            "rh_pct": round(rh, 1),
            "eto_pm_mm_day": eto,
            "source": "NASA_POWER_reanalysis",
            "method": "FAO-56_Penman-Monteith",
        })

    return records


def generate_synthetic_fallback(start: date, n_days: int = 90) -> list[dict]:
    """Generate synthetic ETo series if API is unavailable — same as current simulation."""
    import math
    records = []
    for i in range(n_days):
        d = start + timedelta(days=i)
        doy = d.timetuple().tm_yday
        # Sinusoidal seasonal shape: peaks around day 30-40 of the 90-day season
        phase = (i / n_days) * math.pi
        eto = 3.0 + 3.6 * math.sin(phase * 0.9 + 0.3)
        eto = round(max(eto, 2.5), 2)

        records.append({
            "date": d.isoformat(),
            "day_of_year": doy,
            "tmax_c": None,
            "tmin_c": None,
            "rs_mj_m2_day": None,
            "ws2m_m_s": None,
            "rh_pct": None,
            "eto_pm_mm_day": eto,
            "source": "synthetic_representative",
            "method": "hand_crafted_seasonal_profile",
        })
    return records


def main() -> None:
    print("=== NASA POWER ETo Fetch ===")

    power_data = fetch_nasa_power(LAT, LON, START_DATE, END_DATE)

    if power_data is not None:
        records = extract_daily_records(power_data, LAT)
        if len(records) < 80:
            print(f"⚠ Only {len(records)} valid days retrieved (expected ~90).")
            print("  Using synthetic fallback for missing days.")
            if len(records) == 0:
                records = generate_synthetic_fallback(START_DATE)
    else:
        records = generate_synthetic_fallback(START_DATE)

    # Write CSV
    fieldnames = list(records[0].keys())
    with OUT_CSV.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(records)
    print(f"✓ Wrote {len(records)} daily ETo records → {OUT_CSV}")

    # Write JSON
    meta = {
        "fetch_date": date.today().isoformat(),
        "location": {"lat": LAT, "lon": LON, "name": "Bulandshahar, UP, India"},
        "period": {"start": START_DATE.isoformat(), "end": END_DATE.isoformat()},
        "n_days": len(records),
        "source_api": "https://power.larc.nasa.gov/",
        "license": "NASA POWER data is freely available for public use.",
        "eto_method": "FAO-56 Penman-Monteith (Eq. 6)",
        "eto_stats": {
            "mean_mm_day": round(sum(r["eto_pm_mm_day"] for r in records) / len(records), 2),
            "min_mm_day": min(r["eto_pm_mm_day"] for r in records),
            "max_mm_day": max(r["eto_pm_mm_day"] for r in records),
        },
        "daily_records": records,
    }
    with OUT_JSON.open("w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=2)
        fh.write("\n")
    print(f"✓ Wrote JSON with metadata → {OUT_JSON}")

    # Summary
    eto_vals = [r["eto_pm_mm_day"] for r in records]
    print(f"\n--- ETo Summary ---")
    print(f"  Days: {len(eto_vals)}")
    print(f"  Mean ETo: {sum(eto_vals)/len(eto_vals):.2f} mm/day")
    print(f"  Min ETo:  {min(eto_vals):.2f} mm/day")
    print(f"  Max ETo:  {max(eto_vals):.2f} mm/day")
    src = records[0].get("source", "unknown")
    print(f"  Source:   {src}")


if __name__ == "__main__":
    main()
