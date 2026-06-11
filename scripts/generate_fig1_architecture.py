#!/usr/bin/env python3
"""
Generate Figure 1: Tree Passport architecture diagram (4-layer stack).
Outputs: figures/fig1_architecture.png and figures/fig1_architecture.pdf

Revision notes:
  - 300 DPI output for print (≥300 dpi, Frontiers/IEEE standard)
  - Vector PDF for scalable reproduction
  - No embedded caption (caption belongs in manuscript text per journal guidelines)
  - All text ≥ 8pt at final print size
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT_PNG = Path("figures/fig1_architecture.png")
OUT_PDF = Path("figures/fig1_architecture.pdf")
OUT_PNG.parent.mkdir(parents=True, exist_ok=True)

fig, ax = plt.subplots(figsize=(10, 7))
ax.set_xlim(0, 10)
ax.set_ylim(0, 8)
ax.axis("off")

# ── Colour palette ────────────────────────────────────────────────────────────
LAYER_COLORS = ["#2D6A9F", "#1E8449", "#D4AC0D", "#922B21"]
TEXT_COLOR   = "white"
BOX_ALPHA    = 0.93
ARROW_COLOR  = "#555555"

# ── Layer definitions (bottom-up) ─────────────────────────────────────────────
layers = [
    {
        "y": 0.5, "h": 1.3,
        "color": LAYER_COLORS[0],
        "title": "Layer 1 — Tree Extraction",
        "body": "Satellite/UAV imagery → YOLOv8n detection\n"
                "Vegetation-channel blob fallback\n"
                "COCO JSON bounding-box annotations",
    },
    {
        "y": 2.1, "h": 1.3,
        "color": LAYER_COLORS[1],
        "title": "Layer 2 — Identity (Tree Passport)",
        "body": "COCO → GeoJSON (per-image row clustering)\n"
                "Stable ID: BLK01-IMG001-R002-T0003\n"
                "Schema: tree_id, geometry, canopy, source, status",
    },
    {
        "y": 3.7, "h": 1.3,
        "color": LAYER_COLORS[2],
        "title": "Layer 3 — Event Log",
        "body": "Append-only structured events per tree\n"
                "Types: inspection, irrigation issue, phenology,\n"
                "pruning, spray, harvest note, status change",
    },
    {
        "y": 5.3, "h": 1.3,
        "color": LAYER_COLORS[3],
        "title": "Layer 4 — Decision Support",
        "body": "Exception queue: robust Z-score severity ranking\n"
                "Top 5% trees → inspect_tree action\n"
                "FAO-56 ETc = Kc × ETo irrigation simulation",
    },
]

X0, W = 0.5, 9.0
for layer in layers:
    y, h = layer["y"], layer["h"]
    rect = FancyBboxPatch(
        (X0, y), W, h,
        boxstyle="round,pad=0.08",
        facecolor=layer["color"],
        edgecolor="white",
        linewidth=1.5,
        alpha=BOX_ALPHA,
        zorder=3,
    )
    ax.add_patch(rect)
    ax.text(
        X0 + W / 2, y + h - 0.28,
        layer["title"],
        ha="center", va="top",
        fontsize=10.5, fontweight="bold",
        color=TEXT_COLOR, zorder=4,
    )
    ax.text(
        X0 + W / 2, y + h - 0.62,
        layer["body"],
        ha="center", va="top",
        fontsize=8.8, color=TEXT_COLOR,
        linespacing=1.45, zorder=4,
    )

# ── Upward arrows between layers ─────────────────────────────────────────────
arrow_xs = [5.0, 5.0, 5.0]
arrow_ys = [(1.80, 2.10), (3.40, 3.70), (5.00, 5.30)]
arrow_labels = ["per-tree identity records", "structured event log", "ranked exceptions + ET/Kc schedules"]
for (y0, y1), label in zip(arrow_ys, arrow_labels):
    ax.annotate(
        "", xy=(5.0, y1 - 0.03), xytext=(5.0, y0 + 0.03),
        arrowprops=dict(arrowstyle="-|>", color=ARROW_COLOR, lw=1.8),
        zorder=5,
    )
    ax.text(5.35, (y0 + y1) / 2, label,
            ha="left", va="center", fontsize=8, color="#333333",
            style="italic", zorder=5)

# ── No embedded title or caption ──────────────────────────────────────────────
# Per journal guidelines, figure captions belong in the manuscript text,
# not inside the figure image. The figure is self-explanatory via layer labels.

plt.tight_layout(pad=0.3)
plt.savefig(OUT_PNG, dpi=300, bbox_inches="tight")
plt.savefig(OUT_PDF, bbox_inches="tight")  # vector for scalable reproduction
print(f"✓ Saved {OUT_PNG} (300 dpi) and {OUT_PDF} (vector)")
