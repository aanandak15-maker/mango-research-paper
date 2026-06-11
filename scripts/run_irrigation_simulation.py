#!/usr/bin/env python3
"""
FAO-56 ET/Kc Irrigation Simulation — standalone script version.

Simulates one mango growing season (90 days, representing flowering → fruit set → harvest)
using the single crop coefficient form: ETc = Kc × ETo.

Runs multiple scenarios:
  - 3 Kc values: 0.70 (conservative), 0.85 (mid-season baseline), 1.00 (peak season)
  - 2 ETo series: average-season and high-season
  - 3 application efficiencies: 0.75 (flood), 0.85 (drip), 0.95 (precision drip)

All outputs are SIMULATED depths under stated assumptions.
No field validation of soil moisture, plant water status, yield, or water savings.

References:
  FAO-56: Allen et al. (1998), Chapter 6 (single Kc approach).
  Mango Kc ranges: Australian Mangoes industry guidance (2022); mango water-use
  literature (Castellanos et al., 2018) informed the 0.70–1.00 range.
"""

from __future__ import annotations

import csv
import json
from datetime import date, timedelta
from pathlib import Path


# ── Simulation parameters ─────────────────────────────────────────────────────
# Default fallback dates if NASA POWER JSON is missing
SEASON_DAYS = 90                   # one season: flowering → early fruit set

# Reference ETo series (mm/day) — 90 values representing a semi-arid season
# Source: representative FAO-56 Table 19 example values for semi-arid tropics;
# scaled to match reported mango-growing-region ETo (4–7 mm/day peak).
# Average-season series: gradually peaks mid-season then drops.
ETO_AVERAGE = (
    [4.8, 4.9, 5.0, 5.0, 5.1, 5.1, 5.2, 5.2, 5.3, 5.3] +  # days 1-10
    [5.4, 5.4, 5.5, 5.5, 5.6, 5.6, 5.7, 5.7, 5.8, 5.8] +  # days 11-20
    [5.9, 6.0, 6.1, 6.2, 6.3, 6.3, 6.4, 6.4, 6.5, 6.5] +  # days 21-30 peak
    [6.6, 6.6, 6.5, 6.5, 6.4, 6.4, 6.3, 6.3, 6.2, 6.1] +  # days 31-40
    [6.0, 5.9, 5.8, 5.7, 5.6, 5.5, 5.4, 5.3, 5.2, 5.1] +  # days 41-50
    [5.0, 4.9, 4.8, 4.7, 4.6, 4.5, 4.5, 4.5, 4.4, 4.4] +  # days 51-60
    [4.3, 4.3, 4.2, 4.2, 4.1, 4.1, 4.0, 4.0, 3.9, 3.9] +  # days 61-70
    [3.8, 3.8, 3.7, 3.7, 3.6, 3.6, 3.5, 3.5, 3.5, 3.5] +  # days 71-80
    [3.4, 3.4, 3.4, 3.3, 3.3, 3.2, 3.2, 3.1, 3.1, 3.0]    # days 81-90
)

# High-season series: elevated ETo simulating a drought or heat anomaly year
ETO_HIGH = [x * 1.18 for x in ETO_AVERAGE]

# Calendar irrigation: typical flat-rate application
CALENDAR_IRRIGATION_MM_PER_DAY = 5.5

# Crop coefficient scenarios (90-day series)
# Standard FAO-56 stage-varying curve based on Durán-Zuazo et al. (2011) (flowering: 0.43, fruit set: 0.67, fruit growth: 0.63)
# compared against static Kc baselines (0.70, 0.85, 1.00).
def get_stage_varying_kc(day_idx: int) -> float:
    day = day_idx + 1
    if 1 <= day <= 30:
        return 0.43
    elif 31 <= day <= 45:
        fraction = (day - 30) / 15.0
        return round(0.43 + fraction * (0.67 - 0.43), 3)
    elif 46 <= day <= 75:
        return 0.67
    elif 76 <= day <= 90:
        fraction = (day - 75) / 15.0
        return round(0.67 + fraction * (0.63 - 0.67), 3)
    return 0.63

KC_SCENARIOS = {
    "Kc_0.70_conservative": [0.70] * 90,
    "Kc_0.85_baseline":     [0.85] * 90,
    "Kc_1.00_peak_season":  [1.00] * 90,
    "Kc_stage_varying":     [get_stage_varying_kc(i) for i in range(90)],
}

# Application efficiency scenarios
EFF_SCENARIOS = {
    "flood_0.75":      0.75,
    "drip_0.85":       0.85,
    "precision_0.95":  0.95,
}

OUTPUT_DAILY = Path("data/derived/irrigation_simulation_daily.csv")
OUTPUT_SUMMARY = Path("data/derived/irrigation_simulation_results.csv")
OUTPUT_JSON = Path("data/derived/irrigation_simulation_results.json")


def load_eto_series() -> tuple[list[float], list[float], date]:
    """Load ETo series from NASA POWER JSON or fallback to synthetic."""
    json_path = Path("data/derived/nasa_power_eto_daily.json")
    if json_path.exists():
        try:
            with json_path.open("r", encoding="utf-8") as fh:
                meta = json.load(fh)
            eto_average = [r["eto_pm_mm_day"] for r in meta["daily_records"]]
            start_date_str = meta["period"]["start"]
            start_date = date.fromisoformat(start_date_str)
            print(f"Loaded {len(eto_average)} ETo values from {json_path} (NASA POWER, start date: {start_date})")
            eto_high = [round(x * 1.18, 3) for x in eto_average]
            return eto_average, eto_high, start_date
        except Exception as e:
            print(f"Error loading ETo from JSON: {e}")

    # Fallback to the original hard-coded ETO_AVERAGE
    print("Falling back to synthetic ETo series")
    eto_average = ETO_AVERAGE
    eto_high = [round(x * 1.18, 3) for x in eto_average]
    return eto_average, eto_high, date(2026, 3, 1)


def run_season(
    eto_series: list[float],
    kc_series: list[float],
    efficiency: float,
    calendar_mm: float,
    season_start: date,
) -> list[dict]:
    """Run one season simulation; return per-day rows."""
    rows = []
    for day_idx, eto in enumerate(eto_series):
        sim_date = season_start + timedelta(days=day_idx)
        kc = kc_series[day_idx]
        etc = round(kc * eto, 3)
        et_kc_irr = round(etc / efficiency, 3)
        diff = round(calendar_mm - et_kc_irr, 3)
        rows.append(
            {
                "date": sim_date.isoformat(),
                "day": day_idx + 1,
                "eto_mm": round(eto, 3),
                "kc": kc,
                "etc_mm": etc,
                "application_efficiency": efficiency,
                "et_kc_irrigation_mm": et_kc_irr,
                "calendar_irrigation_mm": round(calendar_mm, 3),
                "calendar_minus_etkc_mm": diff,
            }
        )
    return rows


def summarise(rows: list[dict]) -> dict:
    cal_total = sum(r["calendar_irrigation_mm"] for r in rows)
    etkc_total = sum(r["et_kc_irrigation_mm"] for r in rows)
    diff_total = cal_total - etkc_total
    return {
        "season_days": len(rows),
        "calendar_total_mm": round(cal_total, 1),
        "et_kc_total_mm": round(etkc_total, 1),
        "calendar_minus_etkc_total_mm": round(diff_total, 1),
        "pct_diff": round(100 * diff_total / cal_total, 1) if cal_total else 0,
    }


def main() -> None:
    print("=== FAO-56 Irrigation Simulation ===")
    OUTPUT_DAILY.parent.mkdir(parents=True, exist_ok=True)

    eto_average, eto_high, season_start = load_eto_series()

    eto_series_map = {
        "average_season": eto_average,
        "high_season":    eto_high,
    }

    daily_fieldnames = [
        "scenario_id", "eto_series", "kc_label", "efficiency_label",
        "date", "day", "eto_mm", "kc", "etc_mm",
        "application_efficiency", "et_kc_irrigation_mm",
        "calendar_irrigation_mm", "calendar_minus_etkc_mm",
    ]

    summary_rows = []
    all_daily_rows = []

    for eto_label, eto_series in eto_series_map.items():
        for kc_label, kc_series in KC_SCENARIOS.items():
            for eff_label, eff in EFF_SCENARIOS.items():
                scenario_id = f"{eto_label}__{kc_label}__{eff_label}"
                daily = run_season(eto_series, kc_series, eff, CALENDAR_IRRIGATION_MM_PER_DAY, season_start)
                summ = summarise(daily)

                for row in daily:
                    row["scenario_id"] = scenario_id
                    row["eto_series"] = eto_label
                    row["kc_label"] = kc_label
                    row["efficiency_label"] = eff_label
                    all_daily_rows.append(row)

                kc_mean = round(sum(kc_series) / len(kc_series), 3)

                summary_rows.append(
                    {
                        "scenario_id": scenario_id,
                        "eto_series": eto_label,
                        "kc_label": kc_label,
                        "kc_value": kc_mean,
                        "efficiency_label": eff_label,
                        "efficiency_value": eff,
                        "season_days": summ["season_days"],
                        "calendar_total_mm": summ["calendar_total_mm"],
                        "et_kc_total_mm": summ["et_kc_total_mm"],
                        "calendar_minus_etkc_total_mm": summ["calendar_minus_etkc_total_mm"],
                        "pct_diff_calendar_vs_etkc": summ["pct_diff"],
                        "claim_boundary": (
                            "Simulation only. No field soil moisture, plant water "
                            "status, yield, or water savings are measured or implied."
                        ),
                        "assumptions": (
                            f"FAO-56 single crop coefficient approach; ETo series={eto_label}; "
                            f"Kc_label={kc_label} (mean Kc={kc_mean}); application efficiency={eff}; "
                            f"calendar rate={CALENDAR_IRRIGATION_MM_PER_DAY} mm/day fixed; "
                            f"no soil water balance; no rainfall; 90-day season."
                        ),
                    }
                )

    # Write daily CSV
    with OUTPUT_DAILY.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=daily_fieldnames)
        writer.writeheader()
        writer.writerows(all_daily_rows)
    print(f"✓ Daily simulation: {len(all_daily_rows)} rows → {OUTPUT_DAILY}")

    # Write summary CSV
    summary_fieldnames = list(summary_rows[0].keys())
    with OUTPUT_SUMMARY.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=summary_fieldnames)
        writer.writeheader()
        writer.writerows(summary_rows)
    print(f"✓ Summary simulation: {len(summary_rows)} scenarios → {OUTPUT_SUMMARY}")

    # Write JSON for manuscript table
    with OUTPUT_JSON.open("w", encoding="utf-8") as fh:
        json.dump(
            {
                "simulation_run_date": date.today().isoformat(),
                "season_start": season_start.isoformat(),
                "season_days": SEASON_DAYS,
                "calendar_rate_mm_per_day": CALENDAR_IRRIGATION_MM_PER_DAY,
                "scenarios": summary_rows,
            },
            fh,
            indent=2,
        )
        fh.write("\n")
    print(f"✓ JSON results → {OUTPUT_JSON}")

    # Print Table 6 preview
    print("\n--- Table 6 Preview (selected scenarios) ---")
    selected = [r for r in summary_rows if r["kc_label"] == "Kc_stage_varying"]
    print(f"{'Scenario':<45} {'Cal mm':>8} {'ETKc mm':>8} {'Diff mm':>9} {'% diff':>7}")
    for r in selected:
        label = f"{r['eto_series']} / {r['efficiency_label']}"
        print(
            f"  {label:<43} {r['calendar_total_mm']:>8.1f} "
            f"{r['et_kc_total_mm']:>8.1f} "
            f"{r['calendar_minus_etkc_total_mm']:>9.1f} "
            f"{r['pct_diff_calendar_vs_etkc']:>7.1f}%"
        )


if __name__ == "__main__":
    main()
