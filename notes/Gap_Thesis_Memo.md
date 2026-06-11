# Gap & Thesis Memo: Mango Tree Passport / Exceptions-First Orchard OS

Search date: 2026-06-09  
Working paper type: systems + benchmark + simulation preprint

## Research Question

Can a mango orchard be represented as a per-tree digital operating layer, where remote-sensing-derived tree instances receive stable IDs, structured event records, exception rankings, and simulation-only irrigation schedules, without making unvalidated field-yield or real-world water-saving claims?

## Defensible Thesis

A publishable home-only contribution is possible if the paper is framed as a reproducible systems benchmark, not a field agronomy trial. The defensible claim is:

> Public and curated orchard imagery can support a reproducible Tree Passport pipeline that maps individual tree instances, assigns operational IDs, records structured tree events, ranks abnormal trees for inspection, and simulates FAO-56 ET/Kc irrigation scenarios under explicit assumptions.

The paper should not claim yield improvement, disease reduction, labor savings, or real water savings until field validation is completed.

## What Existing Literature Already Proves

1. Mango-specific tree segmentation is feasible. Mango Tree Net demonstrates semantic segmentation and individual crown detection from high-resolution UAV imagery, including handling touching or overlapping crowns.
2. Mango tree counting from high-resolution satellite/GEE-derived imagery is feasible enough for a home benchmark. The Bulandshahar mango satellite dataset and related YOLOv8-family work provide a concrete public starting point.
3. Mango canopy delineation workflows are moving toward practical detector + segmentation-refinement pipelines. YOLO + SAM-style methods are directly relevant to low-cost annotation and canopy boundary refinement.
4. Orchard localization is becoming a system problem, not just a model problem. SeeTree provides an open-source precedent for orchard localization, tree detection, and operational field navigation.
5. Tree and orchard datasets outside mango can serve as robustness checks. Apple MOTS, TreeFinder, NEON/large-scale tree crown resources, and TreeScope offer benchmark ideas, though none should be treated as direct mango validation.
6. FAO-56 ET/Kc is an accepted irrigation-scheduling simulation basis. It supports simulation-only irrigation comparisons if ETo, Kc assumptions, crop stage, and local calibration uncertainty are documented.

## Core Research Gap

Most existing work optimizes one component: tree segmentation, canopy delineation, tree counting, fruit detection, orchard localization, or irrigation scheduling. The gap is an operational architecture that connects those components into a persistent tree-level record:

- tree instance -> stable tree ID
- tree ID -> geometry and canopy proxy
- tree ID -> event schema
- tree ID -> anomaly score / inspection queue
- orchard block -> ET/Kc simulation
- dashboard output -> weekly operational decision support

That integration gap is useful for funders because it shows how field trials would be instrumented and measured.

## Proposed Paper Claim Boundaries

Validated from home:

- Public-data tree detection/counting/segmentation metrics.
- Reproducible conversion from detections to `trees.geojson`.
- Rule-based or model-based row/position IDs such as `BLOCK-ROW-TREE`.
- Tree Passport schema and event log schema.
- Exception queue generation from canopy area, neighbor distance, detection confidence, missing-tree flags, and change indicators where multi-date imagery exists.
- FAO-56 ET/Kc schedule simulation under declared weather and crop-coefficient assumptions.

Not validated from home:

- True yield improvement.
- Real water savings.
- Pest or disease reduction.
- Labor savings.
- Grower adoption.
- Stable IDs across pruning cycles, canopy closure, storm damage, and sensor changes.

## Recommended Benchmark Design

Minimum viable evidence package:

1. Mango microset:
   - Source: public mango satellite images or UAV images where licensing permits.
   - Labels: 50-200 tiles/images, COCO format.
   - Tasks: tree detection/counting; optional segmentation if boundaries are visible.
   - Metrics: mAP50, mean absolute count error, relative count error, IoU/Dice if segmentation labels exist.

2. Pipeline output:
   - `trees.geojson`: `tree_id`, centroid, row_id, confidence, canopy_area_proxy, source_image_id.
   - `tree_passport_schema.json`: persistent identity and geometry.
   - `tree_event_schema.json`: inspection, pruning, irrigation issue, spray, harvest note.

3. Exception engine:
   - Baselines: robust z-score and IsolationForest.
   - Features: canopy area proxy, local neighbor spacing, row deviation, detection confidence, missing-tree flag, temporal change if available.
   - Output: top 1%, 3%, and 5% tree inspection queues.
   - Home-only evaluation: hit rate on deliberately labeled hard cases, plus expert-readable examples.

4. Irrigation simulation:
   - Method: `ETc = Kc x ETo`.
   - Compare calendar irrigation vs ET/Kc schedule.
   - Report only simulated water applied and simulated stress-risk flags.
   - Include sensitivity analysis across Kc values and ETo scenarios.

## Suggested Preprint Title

Tree Passport: A Reproducible Exception-Based Digital Twin Architecture for Mango Orchards Using Remote Sensing Tree Mapping and FAO-56 Irrigation Simulation

## Abstract Draft

Per-tree management is a practical goal for high-value orchards, but existing mango remote-sensing work is often limited to tree segmentation, canopy delineation, or counting. We propose Tree Passport, a reproducible systems architecture that converts public or curated mango orchard imagery into persistent tree-level records, row-position identifiers, structured event logs, exception-first inspection queues, and FAO-56 ET/Kc irrigation simulations. The study is designed as a home-executable benchmark and simulation package rather than a field agronomy trial. We evaluate tree detection/counting and optional segmentation on a mango micro-label set, convert detections to geospatial tree records, rank abnormal trees using robust statistical and IsolationForest baselines, and compare calendar irrigation against ET/Kc-driven schedules under explicit assumptions. The contribution is a transparent workflow for digitalizing every tree and prioritizing field validation, while avoiding unverified claims about yield, water savings, or grower outcomes.

## Highest-Value Next Work

1. Verify licenses for the mango satellite data and any UAV sources.
2. Create a small COCO micro-label set from mango imagery.
3. Implement the schema and no-training baseline first: detection boxes/manual labels -> row IDs -> `trees.geojson` -> exception queue.
4. Add model baselines only after the data and schema are stable.
5. Keep irrigation results in a separate simulation section with bold limitation language.

## Source Notes

See `sources/LiteratureMatrix.csv` for the evidence matrix and source URLs.
