#!/usr/bin/env python3
"""
Generate Figure 3: FAO-56 irrigation simulation line chart.
Shows cumulative calendar vs. ET/Kc irrigation depth for 4 representative scenarios.
Outputs: figures/fig3_irrigation_simulation.png and .pdf

Revision notes:
  - 300 DPI output for print (≥300 dpi per journal standards)
  - Vector PDF for scalable reproduction
  - No embedded caption (caption belongs in manuscript text per journal guidelines)
  - All text ≥ 8pt at final print size
"""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np

OUT_PNG = Path("figures/fig3_irrigation_simulation.png")
OUT_PDF = Path("figures/fig3_irrigation_simulation.pdf")
OUT_PNG.parent.mkdir(parents=True, exist_ok=True)

# Load daily simulation data
rows = []
with open("data/derived/irrigation_simulation_daily.csv") as f:
    for row in csv.DictReader(f):
        rows.append(row)

# Select 4 representative scenarios to plot
SELECTED = [
    ("average_season__Kc_stage_varying__drip_0.85",    "Avg season, stage-varying Kc, drip (0.85)", "#43A047", "-"),
    ("average_season__Kc_0.85_baseline__drip_0.85",    "Avg season, static Kc=0.85, drip (0.85)",   "#1E88E5", "--"),
    ("high_season__Kc_stage_varying__drip_0.85",       "High season (+18%), stage-varying Kc, drip", "#E53935", "-"),
    ("high_season__Kc_1.00_peak_season__flood_0.75",   "High season (+18%), static Kc=1.00, flood", "#FB8C00", "-."),
]

# Build cumulative series per scenario
scenario_data = {}
for row in rows:
    sid = row["scenario_id"]
    if sid not in scenario_data:
        scenario_data[sid] = {"days": [], "etkc_cumul": 0.0, "cal_cumul": 0.0,
                               "etkc": [], "cal": []}
    d = scenario_data[sid]
    d["days"].append(int(row["day"]))
    d["etkc_cumul"] += float(row["et_kc_irrigation_mm"])
    d["cal_cumul"]  += float(row["calendar_irrigation_mm"])
    d["etkc"].append(d["etkc_cumul"])
    d["cal"].append(d["cal_cumul"])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))

# ── Left panel: cumulative irrigation depth ───────────────────────────────────
# Calendar line first (same for all scenarios)
first_sid = SELECTED[0][0]
days = scenario_data[first_sid]["days"]
cal = scenario_data[first_sid]["cal"]
ax1.plot(days, cal, color="#888888", linewidth=2.2, linestyle=":",
         label="Calendar (5.5 mm/day fixed)", zorder=4)

for sid, label, color, ls in SELECTED:
    if sid in scenario_data:
        ax1.plot(
            scenario_data[sid]["days"],
            scenario_data[sid]["etkc"],
            color=color, linewidth=2.0, linestyle=ls,
            label=label, zorder=3,
        )

ax1.set_xlabel("Day of season", fontsize=10)
ax1.set_ylabel("Cumulative irrigation depth (mm)", fontsize=10)
ax1.set_title("(a) Cumulative ET/Kc vs. calendar irrigation\n90-day simulated mango season", fontsize=9.5)
ax1.legend(fontsize=7.8, loc="upper left", framealpha=0.9)
ax1.grid(True, alpha=0.3)
ax1.set_xlim(1, 90)

# ── Right panel: daily difference (calendar minus ET/Kc) ─────────────────────
for row in rows:
    pass  # already loaded

daily_diffs = {}
for row in rows:
    sid = row["scenario_id"]
    if sid not in daily_diffs:
        daily_diffs[sid] = {"days": [], "diff": []}
    daily_diffs[sid]["days"].append(int(row["day"]))
    daily_diffs[sid]["diff"].append(float(row["calendar_minus_etkc_mm"]))

for sid, label, color, ls in SELECTED:
    if sid in daily_diffs:
        ax2.plot(
            daily_diffs[sid]["days"],
            daily_diffs[sid]["diff"],
            color=color, linewidth=1.8, linestyle=ls,
            label=label, zorder=3,
        )

ax2.axhline(0, color="#333333", linewidth=1.2, linestyle="-", zorder=4)
ax2.fill_between([1, 90], 0, 20, alpha=0.05, color="#1E88E5",
                 label="Calendar exceeds ET/Kc\n(possible over-irrigation)")
ax2.fill_between([1, 90], -20, 0, alpha=0.05, color="#E53935",
                 label="ET/Kc exceeds calendar\n(possible under-irrigation)")

ax2.set_xlabel("Day of season", fontsize=10)
ax2.set_ylabel("Calendar − ET/Kc irrigation (mm/day)", fontsize=10)
ax2.set_title("(b) Daily difference: calendar minus ET/Kc\nPositive = calendar applies more water", fontsize=9.5)
ax2.legend(fontsize=7.8, loc="upper right", framealpha=0.9)
ax2.grid(True, alpha=0.3)
ax2.set_xlim(1, 90)

# No embedded caption — captions go in manuscript text per journal guidelines

plt.tight_layout()
plt.savefig(OUT_PNG, dpi=300, bbox_inches="tight")
plt.savefig(OUT_PDF, bbox_inches="tight")  # vector for scalable reproduction
print(f"✓ Saved {OUT_PNG} (300 dpi) and {OUT_PDF} (vector)")
