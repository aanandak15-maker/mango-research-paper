# Tree Passport: A Reproducible Exception-Based Digital Twin Architecture for Mango Orchards

[![Pipeline Status](https://img.shields.io/badge/Pipeline-Verified-success.svg)](scripts/validate_package.sh)
[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC_BY--NC_4.0-lightgrey.svg)](https://creativecommons.org/licenses/by-nc/4.0/)

This repository contains the research package, processing scripts, decision-support schemas, and irrigation sensitivity results for the [Tree Passport preprint on Zenodo](https://doi.org/10.5281/zenodo.24845231).

## Cite the preprint

Anand. (2026). *Tree Passport: A Methods Framework for Per-Tree Mango Orchard Digitalization Using Remote Sensing Tree Mapping and FAO-56 Irrigation Simulation*. Zenodo. [doi:10.5281/zenodo.24845231](https://doi.org/10.5281/zenodo.24845231)

---

## 📖 Overview

In precision agriculture, remote sensing models are highly capable of detecting trees, segmenting canopies, and generating counts. However, standard detection outputs are ephemeral—disappearing once an analysis run completes. Without a persistent identity record, it is impossible to track individual tree health across seasons, attach historical event logs, prioritize agronomic inspections, or build a true digital twin.

This package implements and verifies a **Four-Layer Tree Passport Architecture** designed to address this gap:

```
┌─────────────────────────────────────────┐
│  Layer 4: Decision Support              │  ← Exception Queue + FAO-56 Irrigation
├─────────────────────────────────────────┤
│  Layer 3: Event Ledger                  │  ← Append-only Tree Event Logs
├─────────────────────────────────────────┤
│  Layer 2: Identity Layer                │  ← Persistent UUIDv5 Spatiotemporal IDs
├─────────────────────────────────────────┤
│  Layer 1: Tree Extraction & Mapping     │  ← YOLOv8n + Vegetation Blob Fallback
└─────────────────────────────────────────┘
                    ▲
         Raw Satellite Imagery (Bulandshahar Dataset)
```

---

## 📊 Core Findings & Package Metrics

The entire pipeline has been run end-to-end and validated. The following metrics are derived from the execution run on the local sample:

### 1. Computer Vision & Tree Mapping (Layer 1 & 2)
* **Dataset Composition:** 50 high-resolution satellite image patches from the Bulandshahar mango orchard dataset.
* **Extraction Success:** 41 images yielded successful tree detections, while 9 images had zero detections (filtered/empty zones).
* **Mapped Tree Population:** **260 unique tree instances** successfully extracted and cataloged.
* **Extraction Methods:**
  * **YOLOv8n Zero-Shot Detection:** 37 tree canopies (high-confidence matches).
  * **Vegetation Blob Fallback:** 223 tree canopies (low-contrast/dense canopy recovery).
* **Identity Assignment:** 260 spatiotemporally stable UUIDv5 identifiers generated without a single collision.

### 2. Decision Support & Irrigation Simulation (Layer 4)
* **Anomalous Trees Flagged:** **13 trees** ranked in the top 5% exception queue for prioritized field inspection due to canopy degradation or spacing exceptions.
* **FAO-56 Sensitivity Scenarios:** **24 scenarios** simulated over a 90-day season crossing 2 weather regimes (Average vs. High demand), 4 crop coefficient models ($K_c$), and 3 application efficiencies (Flood 75%, Drip 85%, Precision 95%).
* **Schedule Divergence:** Water requirements under ET-based scheduling diverged from static calendar irrigation (5.5 mm/day) by **$-76.3\%$ to $+30.7\%$**, demonstrating a high potential for either water saving or deficit prevention depending on specific environmental conditions and equipment.

---

## 🗂 Workspace Structure

This project is organized as follows:

*   **[`RESEARCHER_MANUAL.md`](RESEARCHER_MANUAL.md)**: 📕 **Core documentation.** Detailed guide explaining what was built, design decisions, claim boundaries, and guidelines for presenting this work to academic reviewers or faculty.
*   **`paper/`**: Draft manuscripts.
    *   [`tree_passport_manuscript.md`](paper/tree_passport_manuscript.md): The full markdown manuscript.
    *   `tree_passport_manuscript.docx`: Word version of the manuscript.
*   **`figures/`**: Visual artifacts used in the paper.
    *   `fig1_architecture.png`: Schematic diagram of the four-layer architecture.
    *   `fig2_tree_passport_example.png`: Tree detection bounding boxes, stable IDs, and GeoJSON structure.
    *   `fig3_irrigation_simulation.png`: Scenario sensitivity plots.
*   **`data/derived/`**: 📂 **Real pipeline outputs.**
    *   [`mango_microset_coco.json`](data/derived/mango_microset_coco.json): Mapped COCO-format boxes for the 260 trees.
    *   [`trees.geojson`](data/derived/trees.geojson): Spatially referenced GeoJSON containing stable IDs, canopy area calculations, and spatial centroids.
    *   [`exceptions_weekly.csv`](data/derived/exceptions_weekly.csv): Prioritized exception queue flagging anomalies.
    *   [`irrigation_simulation_results.json`](data/derived/irrigation_simulation_results.json): Full configuration parameters and daily summary metrics for the 24 sensitivity scenarios.
    *   [`detection_metrics.json`](data/derived/detection_metrics.json): Breakdown of detection confidence, counting stats, and extraction methodology.
*   **`schemas/`**: Formal JSON validation schemas.
    *   [`tree_passport_schema.json`](schemas/tree_passport_schema.json): Specification for Layer 2 metadata (stable ID, geometry, canopy attributes).
    *   [`tree_event_schema.json`](schemas/tree_event_schema.json): Specification for Layer 3 append-only ledger entries.
*   **`scripts/`**: Complete Python/Bash execution pipeline.
    *   `validate_package.sh`: Automated directory check and validation script.
    *   `download_mango_sample.sh`: Script to fetch sample patches.
    *   `coco_to_tree_passports.py`: Converts raw COCO labels into standardized GeoJSON passports.
    *   `generate_exception_queue.py`: Ranks individual trees based on anomalous physical characteristics.
    *   `run_irrigation_simulation.py`: Models ET-based crop water requirements using FAO-56.
*   **`sources/`**: Primary research context.
    *   `LiteratureMatrix.csv`: Systematic review matrix covering related mango mapping literature.
    *   `data_sources.md`: Summary of public datasets and licensing limitations.
*   **`notes/`**: Research diaries and theoretical scoping memos.

---

## 🚀 Reproduction & Verification

To verify the integrity of the package structure, run:
```bash
bash scripts/validate_package.sh
```

To run the pipeline locally and regenerate the derived data:
1. **Download source patches (Bulandshahar dataset):**
   ```bash
   bash scripts/download_mango_sample.sh 50
   ```
2. **Translate COCO detections to Tree Passports:**
   ```bash
   python3 scripts/coco_to_tree_passports.py
   ```
3. **Prioritize anomalies in the exception queue:**
   ```bash
   python3 scripts/generate_exception_queue.py
   ```
4. **Execute the FAO-56 irrigation simulation:**
   ```bash
   python3 scripts/run_irrigation_simulation.py
   ```

---

## ⚠️ Claim Scoping & Source Caution

1.  **Desk-Based Systems/Preprint Scope:** This paper proposes a *methodological systems framework*. It does not present field measurements of soil moisture, yield changes, real-world water savings, or grower adoption rates. The crop water requirements are simulated based on historical meteorology and standard FAO-56 equations.
2.  **Dataset License Status:** The raw satellite image patches from the Bulandshahar dataset do not currently carry an open-redistribution license. Consequently, raw images are ignored in `.gitignore` and are not distributed publicly in this repository. Derived analytical outputs (COCO boundaries, GeoJSON shapes, and aggregated CSV data) are shared for research reproducibility.
