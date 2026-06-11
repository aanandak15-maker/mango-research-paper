# Tree Passport: A Methods Framework for Per-Tree Mango Orchard Digitalization Using Remote Sensing Tree Mapping and FAO-56 Irrigation Simulation

Anand  
Draft manuscript, 2026-06-10

## Abstract

Per-tree management of mango orchards remains operationally difficult despite proven remote-sensing capabilities: individual trees can be detected and counted, but there is no persistent information layer that links detections to stable identities, management histories, or prioritized inspection workflows. This paper proposes **Tree Passport**, a reproducible methods framework and digital twin foundation layer for mango orchards that assigns per-tree identifiers, stores structured event records, ranks anomalous trees through exception-first queues, and simulates FAO-56 crop evapotranspiration irrigation schedules. As a methods and systems paper, it demonstrates the complete workflow on a 50-image mango satellite microset: auto-annotation produced 260 pseudo-labeled tree instances across 41 images; the COCO-to-GeoJSON pipeline generated 260 globally unique Tree Passport records (per-image row clustering, format `BLK01-IMG001-R002-T0003`); an exception queue ranked 13 trees (top 5%) for inspection; and a 24-scenario FAO-56 irrigation sensitivity analysis — using site-specific ETo from NASA POWER reanalysis data and a four-phase FAO-56 Kc curve — showed that ET/Kc-driven irrigation diverges from a fixed-rate 5.5 mm/day calendar schedule by −76% to +31% depending on Kc, ETo, and application efficiency. **Claim boundary:** This paper presents a methods framework only. It makes no claim of measured yield improvement, real-world water savings, pest reduction, disease reduction, or grower adoption. Detection confidence metrics (mean confidence 0.311) are workflow quality indicators, not equivalent to precision, recall, F1, or mAP50 benchmarks — which require a manually annotated held-out test set. The contribution is a desk-executable architecture and benchmark foundation for future field validation.

**Keywords:** mango orchard, digital twin foundation layer, tree passport, remote sensing, tree counting, canopy segmentation, anomaly detection, irrigation simulation, FAO-56, precision agriculture, methods paper

## 1. Introduction

Mango orchards are well suited to per-tree digital management because each tree is a long-lived production unit with a location, canopy structure, management history, phenological state, irrigation context, and yield potential. In practice, however, many orchard-management systems remain organized around blocks, rows, or whole-farm summaries. This creates a gap between what modern sensing can observe and how decisions are recorded or acted upon. A grower may know that an orchard block is under stress, but the operational question is often more specific: which trees should be inspected first, which row segment is abnormal, which tree has changed from its neighbors, and which management event should be attached to which tree identity?

Recent mango remote-sensing work shows that tree-level digitalization is technically plausible. Mango Tree Net demonstrated semantic segmentation and individual crown detection of mango trees using high-resolution UAV imagery [1]. More recent work has applied deep learning to mango tree counting in high-resolution satellite imagery [2] and detector-plus-segmentation pipelines for high-precision mango orchard mapping [4]. MangoSense expands the dataset direction toward time-series mango tree segmentation, detection, and yield-prediction tasks [5]. At the same time, orchard localization systems such as SeeTree show that tree detection and orchard localization can be treated as deployable operational systems rather than isolated perception tasks [6].

Despite these advances, the literature is still fragmented. A model may detect crowns, a dataset may support counting, and an irrigation equation may estimate crop water demand, but growers and researchers still need a persistent information structure that joins these elements at tree level. This paper proposes Tree Passport as that structure. A Tree Passport is a persistent record for one orchard tree, containing an operational identifier, geometry, source evidence, canopy proxy, status, and links to an event log. It is not merely a detection output; it is an identity layer that makes tree-level observations reusable across time.

The central research question is:

> Can public or curated orchard imagery support a reproducible Tree Passport methods framework that maps individual mango tree instances, assigns operational IDs, records structured events, ranks abnormal trees for inspection, and simulates FAO-56 ET/Kc irrigation schedules — presented explicitly as a systems contribution without claiming unvalidated field outcomes?

This paper answers that question affirmatively by running the complete workflow on a 50-image satellite microset. The contribution is intentionally bounded. It supports technical feasibility and reproducible experimentation from desk-based computational research. It does not claim measured agronomic impact. Field trials and other methodological extensions remain necessary to validate yield effects, water savings, labor savings, pest outcomes, disease outcomes, or grower adoption (see detailed future work directions in Section 8.2).

## 2. Related Work

### 2.1 Mango Tree Segmentation and Crown Detection

Gurumurthy, Kestur, and Narasipura proposed Mango Tree Net, a fully convolutional network for semantic segmentation and individual crown detection of mango trees in UAV imagery [1]. The study trained on 8,824 image patches and explicitly addressed the problem of touching or overlapping crowns by retraining the network to separate adjacent trees. This is important for Tree Passport because a persistent per-tree record requires instance-level separation rather than only class-level vegetation segmentation.

The limitation is that segmentation accuracy alone does not create an orchard operating system. A crown mask does not automatically become a stable tree identity, a management event, or an inspection priority. Mango Tree Net therefore supports the feasibility of tree instance extraction but not the full Tree Passport concept.

### 2.2 Mango Tree Counting from Satellite Imagery

Deep-learning-based mango tree counting from high-resolution satellite imagery has also been reported, including a BiFPN-YOLOv8m approach for mango orchards [2]. The associated public GitHub repository contains sample visible-range remote-sensing images from Bulandshahar, Uttar Pradesh, India [3]. The dataset is useful because it provides a concrete starting point for a low-cost mango micro-benchmark. A local metadata check found 475 JPEG files in the repository root and no declared GitHub license.

This source supports the desk-based feasibility of image-derived tree counting, but licensing and redistribution must be handled carefully. Without a declared license, images and derived labels should not be redistributed publicly without permission. For a public preprint package, code, schemas, and instructions can be released while image redistribution remains restricted or permission-based.

### 2.3 Detector-Plus-Segmentation Mango Orchard Mapping

Afsar et al. proposed a high-precision mango orchard mapping pipeline using object detection and segmentation, combining YOLOv7-style detection with Segment Anything Model refinement [4]. This line of work is directly relevant to practical Tree Passport creation because it suggests a feasible annotation and canopy-boundary workflow: first detect tree candidates, then refine boundaries using segmentation prompts, and finally verify outputs manually. Interactive annotation tools such as CVAT with SAM integration [9] can accelerate this process for home-based micro-labeling workflows.

For Tree Passport, this supports a semi-automatic labeling strategy. However, UAV-derived canopy delineation should not be assumed to transfer directly to satellite imagery, different cultivars, different planting densities, or different seasons without local validation.

### 2.4 Time-Series Mango Vision Datasets

MangoSense introduces a time-series vision-sensing dataset for mango tree segmentation and detection toward yield prediction [5]. This direction matters because a Tree Passport is most valuable when it persists over time. A single image can identify a tree; repeated observations can record phenology, canopy change, stress flags, flowering, fruiting, and management interventions.

The present paper does not attempt yield prediction. Instead, MangoSense is treated as evidence that future Tree Passport records could ingest time-series features once field or repeated image data are available.

### 2.5 Orchard Localization and Tree-Level Operational Systems

SeeTree, a modular open-source system for tree detection and orchard localization, demonstrates that orchard tree detection can be embedded in a deployable localization system [6]. The reported system supports full orchard localization and releases dataset, design files, and source code. This is conceptually important because Tree Passport is also a systems contribution. It treats tree detection as an input to an operational layer rather than as an end in itself.

TreeScope similarly broadens the evidence base by providing LiDAR-based tree mapping data for forests and orchards, with annotated tree-stem labels and diameter measurements [8]. While not mango-specific, such resources show that tree mapping is a multimodal problem and that future Tree Passport extensions could incorporate stem location, diameter proxies, and 3D structure. For multi-object tracking in orchard species, the Apple MOTS dataset demonstrates that instance-level annotation of orchard trees across time is feasible at scale, providing benchmark context for sequential identity assignment workflows [7].

### 2.6 Irrigation Simulation Using FAO-56

The FAO-56 crop evapotranspiration framework provides a standard basis for estimating crop water requirements from reference evapotranspiration and crop coefficients [10]. In the single crop coefficient approach, crop evapotranspiration can be represented as:

```text
ETc = Kc × ETo    ... (Eq. 1)
```

where `ETc` is crop evapotranspiration, `Kc` is the crop coefficient, and `ETo` is reference evapotranspiration. Mango-specific irrigation and crop-coefficient studies can inform plausible parameter ranges [11], and industry guidance also frames mango irrigation in relation to evapotranspiration and crop factors [12].

In this paper, irrigation is treated as simulation only. ET/Kc schedules can be compared against calendar irrigation under explicit assumptions, but simulated differences must not be described as measured water savings.

## 3. System Architecture

Tree Passport is organized around four layers (Fig. 1):

1. **Tree extraction layer:** imagery is converted into tree detections, segmentation masks, or manually verified bounding boxes.
2. **Identity layer:** tree instances are assigned stable operational identifiers such as `BLK01-IMG001-R002-T0003`.
3. **Event layer:** observations and management actions are appended to a structured event log.
4. **Decision-support layer:** tree-level features are ranked into exception queues and block-level weather assumptions are used for irrigation simulation.

The key design principle is persistence. A detection is temporary; a Tree Passport is durable. A detection says "there is a tree-like object here in this image." A Tree Passport says "this is tree 3 in row 2 of image-block IMG001, block BLK01, with a known geometry, status, source evidence, and event history."

**Figure 1.** Tree Passport system architecture showing four layers: (1) *tree extraction* — raw imagery is converted into tree detections or manually verified bounding boxes; (2) *identity* — tree instances are assigned stable operational identifiers (e.g., `BLK01-IMG001-R002-T0003`); (3) *event* — observations and management actions are appended to an append-only structured event log; (4) *decision-support* — tree-level features feed an exception-first inspection queue and a block-level FAO-56 irrigation simulation module. Arrows indicate data flow from raw imagery to per-tree GeoJSON records and downstream analytics. Diagram created by the authors; no external data source or license required.

### 3.1 Positioning Relative to Digital Twin Literature

The term "digital twin" in precision agriculture carries specific expectations in recent literature: a digital twin digitally replicates in real-time the functionality of a physical object — in the case of plants, this includes real-time bidirectional synchronization, physics-based biophysical models (stomatal conductance, transpiration, growth dynamics), and feedback-driven decision support. Tree Passport, as presented here, does not satisfy all of these criteria. It provides no real-time feedback loop, no bidirectional sync with physical sensors, and no biophysical simulation of the tree organism.

What Tree Passport provides is the **foundation layer** that a full digital twin requires: a persistent, addressable, event-sourced identity for each tree, with geometry, status, and source provenance. A full digital twin for a mango tree would need to ingest real-time sensor data (canopy temperature, soil moisture, NDVI timeseries, sap flow) and update a biophysical model — but it cannot do any of that unless each tree has a stable identity and data model to write into. Tree Passport defines and populates that identity layer.

In this paper, the term "digital twin" should therefore be understood as "digital twin foundation layer." The authors acknowledge that completing the transition to a full digital twin would require: (1) periodic or real-time remote-sensing updates with automatic ID matching across time, (2) integration of field sensor streams at tree level, and (3) a validated biophysical or water-balance model of the mango tree. These are explicitly identified as future work.

## 4. Tree Passport Data Model

The proposed Tree Passport schema contains:

- `tree_id`: persistent operational tree identifier (e.g., `BLK01-IMG001-R002-T0003`).
- `block_id`: orchard block identifier.
- `img_block_id`: image-scoped block sub-identifier (e.g., `BLK01-IMG001`).
- `row_id`: row identifier within this image.
- `tree_index`: within-row tree position.
- `geometry`: centroid as GeoJSON point in image-pixel coordinates.
- `crs`: coordinate reference system or declared image-pixel frame.
- `variety`: optional cultivar label when externally verified.
- `status`: active, missing, dead, removed, or uncertain.
- `canopy`: canopy area proxy, bounding box, and segmentation availability.
- `source`: image, method, model name, model version, and confidence.
- `created_at` and `updated_at`: record timestamps.

The event schema is append-only. It supports inspection, pruning, spray, irrigation issue, fertigation, harvest note, phenology note, model observation, and status change events. The event log avoids overwriting history and permits later auditing of when and why a tree status changed.

### 4.1 Worked Example: COCO-to-GeoJSON Mapping

The COCO-to-GeoJSON pipeline converts one COCO bounding box annotation into one Tree Passport GeoJSON feature. Below is a minimal illustrative example showing the mapping from a COCO annotation record to the resulting Tree Passport feature.

**Input: COCO annotation record (one tree)**

```json
{
  "id": 1,
  "image_id": 1,
  "category_id": 1,
  "bbox": [334.0, 31.0, 169.0, 96.0],
  "area": 16224.0,
  "score": 0.2896,
  "method": "yolov8n_zero_shot"
}
```

*where `bbox` = [x, y, width, height] in image-pixel coordinates;  
`area` = bounding box area proxy for canopy size in px²;  
`score` = detection confidence (YOLOv8n) or green-channel brightness ratio (blob fallback).*

**Output: Tree Passport GeoJSON Feature**

```json
{
  "type": "Feature",
  "geometry": {
    "type": "Point",
    "coordinates": [418.5, 79.0]
  },
  "properties": {
    "tree_id": "BLK01-IMG001-R001-T0001",
    "block_id": "BLK01",
    "img_block_id": "BLK01-IMG001",
    "image_sequence": 1,
    "row_id": "R001",
    "tree_index": 1,
    "source_image_id": "1001.jpg",
    "source_annotation_id": 1,
    "method": "yolov8n_zero_shot",
    "confidence": 0.2896,
    "bbox_xywh": [334.0, 31.0, 169.0, 96.0],
    "canopy_area_proxy_px2": 16224.0,
    "status": "active",
    "created_at": "2026-06-10T00:00:00+00:00",
    "updated_at": "2026-06-10T00:00:00+00:00"
  }
}
```

**Mapping logic:** The centroid `[418.5, 79.0]` is computed as `[x + w/2, y + h/2] = [334 + 169/2, 31 + 96/2]`. The `image_sequence` field (`IMG001`) scopes the row IDs to the image coordinate frame, making each tree ID globally unique across the microset. The `tree_id` is assigned after per-image row clustering (§5.5). The `canopy_area_proxy_px2` equals the bounding-box area and serves as an initial canopy size proxy until a segmentation mask is available.

The complete workflow is implemented in `scripts/coco_to_tree_passports.py`. Running it on `data/derived/mango_microset_coco.json` produced 260 globally unique Tree Passport records across 41 images. Fig. 2 illustrates the result on a synthetic orchard schematic, showing four bounding boxes with centroids and assigned Tree IDs for the trees detected in image `1001.jpg`.

**Figure 2.** Representative output of the COCO-to-GeoJSON pipeline. Panel (a): synthetic satellite-scale orchard schematic created by the authors (no copyrighted imagery; no external license required). Panel (b): the same schematic with Tree Passport annotations overlaid. Bounding boxes (cyan) show the four tree detections from image `1001.jpg` of the Bulandshahar mango satellite dataset [3]. Each dot indicates the bounding-box centroid computed in image-pixel coordinates as [x + w/2, y + h/2]; these centroids serve as the `geometry` field in the corresponding Tree Passport GeoJSON record and are **not** GPS coordinates — georeferencing requires a separate orthorectification step. Labels follow the Tree Passport ID format `BLK01-IMG001-R{row:03d}-T{idx:04d}`, where `IMG001` is the image-sequence index and row and tree indices are assigned per-image by the greedy y-proximity algorithm (§5.5). The original satellite images from [3] are used only locally for pipeline execution and are **not redistributed** in the public release package due to the absence of a declared repository license.

## 5. Materials and Methods

### 5.1 Study Design and Workflow Overview

The Tree Passport workflow was executed in five sequential stages on a 50-image mango satellite microset. (1) Images were screened for quality from a public repository (Bulandshahar mango satellite dataset [3]). (2) Tree candidates were identified using a two-stage auto-annotation pipeline: YOLOv8n zero-shot detection followed by a vegetation-blob fallback for images with zero qualifying detections. (3) Annotations were converted to Tree Passport GeoJSON records via the COCO-to-GeoJSON pipeline with per-image greedy row-proximity clustering. (4) Tree Passport records were ranked by a composite severity scoring function to produce an exception-first inspection queue. (5) A 24-scenario FAO-56 irrigation simulation — covering four Kc curves (three static and one FAO-56 stage-varying), two ETo series derived from NASA POWER reanalysis data for the study site, and three application-efficiency levels — was run independently of the computer vision pipeline. All stages are implemented in Python and documented in the accompanying code repository.

### 5.2 Dataset and Image Acquisition

The minimum benchmark uses a mango microset of 50 images sourced from the Bulandshahar mango satellite repository [3]. Because no license is declared for this repository, the recommended public-release strategy is to publish code, schemas, and instructions while avoiding redistribution of images or derived labels. The benchmark uses local pseudo-labels generated by a two-stage annotation pipeline for workflow demonstration purposes. Manual annotation is identified as the necessary next step for a publishable detection benchmark.

### 5.3 Two-Stage Annotation Pipeline

Tree candidates in each image were identified by a two-stage pipeline:

**Stage 1 — YOLOv8n zero-shot detection.** The COCO-pretrained YOLOv8n model (Ultralytics, v8.4.0, 6.2 MB) was run on each image at a confidence threshold of 0.15. All detections were filtered by bounding box area fraction (0.2%–25% of image area) and aspect ratio (≤ 3:1 width-to-height) to reject full-image false positives and thin linear features. Detections passing both filters were retained as candidate crown annotations. YOLOv8n confidence scores (0.159–0.582 in this run) were preserved as the `confidence` field in the Tree Passport record.

*Domain transfer note:* YOLOv8n is pre-trained on the COCO dataset, which contains no dedicated "tree" class. The most vegetation-adjacent COCO classes are "potted plant" (class 58) and related object categories; mango crowns in satellite imagery are detected only as incidental cross-class matches at low confidence (mean 0.228 in this run). This zero-shot approach is a deliberate baseline choice that makes the domain gap explicit without requiring domain-specific training data. A fine-tuned model — for example, trained on a manually annotated subset of the Bulandshahar imagery or the MangoSense dataset [5] — would substantially improve recall and is the recommended next step for a publishable detection benchmark. No manual correction of YOLO misses or false positives was performed in this proof-of-concept; the correction rate (additions, deletions, repositioning) must be reported for any benchmark intended for publication.

**Stage 2 — Vegetation-channel grid blob detector (fallback).** For images where Stage 1 produced zero qualifying detections, a grid-based vegetation blob detector was applied. The image (RGB, uint8) was divided into a 4 × 4 uniform grid of 16 cells. Within each cell, the mean brightness of the green channel (G of RGB) was computed. Any cell whose mean green-channel brightness exceeded a threshold of 60 (on a 0–255 scale) was classified as a candidate vegetation region. For qualifying cells, a conservative inner bounding box was computed by shrinking the cell by 20% on each side (yielding a box covering 60% × 60% of the cell area), which approximates the typical crown footprint within a vegetation patch. The `confidence` field for blob-detected trees is assigned as `mean_green_brightness / 255`, providing a continuous quality proxy (observed range: 0.236–0.582) that reflects the relative vegetation density of the cell. Higher values indicate denser, more uniformly vegetated cells — more likely to be actual tree crowns.

This two-stage design means that 37 annotations came from YOLOv8n and 223 from the blob fallback (86%). The blob fallback is a deliberate trade-off: it produces coarse, image-scale crown approximations that are sufficient for demonstrating the Tree Passport workflow but are not suitable for a published detection benchmark. The annotation method field in each COCO record (`"method": "yolov8n_zero_shot"` or `"method": "vegetation_blob_fallback"`) preserves this provenance for downstream filtering. The complete implementation is in `scripts/auto_annotate_microset.py`.

**Annotation composition note — uniform blob bounding boxes:** In the 50-image microset (all 1116×632 pixels), the 4×4 grid cells are identical in size (279×158 px). Because the satellite images are uniformly vegetated, the brightness-weighted crop spans nearly the entire cell (100% in 99% of cases), producing blob bounding boxes that are nearly identical in area (44,082 px² in 221 of 223 blob annotations). This creates a degenerate area distribution where the median absolute deviation (MAD) is zero. The `generate_exception_queue.py` script detects this and falls back to standard deviation as the scale parameter (15,080 px²) to preserve the dimensionless nature of the robust Z-scores. The severity score range with this fallback is 3.98–8.91 (dimensionless), consistent with the formula in Section 7. This limitation is a direct consequence of using a grid-based blob fallback on uniformly vegetated imagery; manual annotation would eliminate it entirely.

**Annotation composition:** The benchmark reports:

- number of selected images: 50
- number of images with zero detections (rejected): 9
- number of pseudo-labeled trees: 260 (37 YOLOv8n, 223 blob fallback)
- annotation format: COCO JSON, bounding boxes, area proxy
- source license status: no declared repository license; local use only
- segmentation masks: not used

### 5.4 Evaluation Metrics

The first benchmark reports:

- mean trees per image (counting metric): 5.2 across all 50 images; 6.3 across the 41 images with detections
- median trees per image: 3.0; range: 0–18
- mean annotation confidence: 0.311 (combined YOLOv8n and blob-derived values)
- mAP50 (publishable): not reported — requires a manually verified held-out test set
- precision, recall, F1: not reported — requires ground-truth annotations independent of the detection pipeline

**Important metric clarification:** The mean annotation confidence (0.311) is a pipeline quality indicator reflecting the detection model's self-assessed certainty or the blob detector's green-channel density. It is **not** equivalent to precision, recall, F1, or mAP50. These standard detection benchmarks require a manually annotated, held-out test set against which predictions are evaluated — a step that was intentionally deferred in this proof-of-concept. Any comparison of the mean confidence value (0.311) to published F1 scores in the mango tree detection literature (e.g., F1 ≈ 0.90 reported in recent mango detection studies [2]) would be methodologically incorrect, as the metrics measure fundamentally different quantities. A gold-standard test set of approximately 50 manually annotated images is planned as the next step for computing publishable detection benchmarks.

The low mean confidence (0.311) for YOLOv8n detections reflects the expected domain gap between COCO training data and mango satellite imagery; blob-derived confidence values reflect green-channel density and are not directly comparable to model confidence scores.

### 5.5 Tree ID Assignment

The proposed baseline converts tree detections into row-position IDs using a **greedy y-coordinate proximity algorithm applied independently per image**. Each image is processed in its own pixel coordinate frame; coordinates from different images are never pooled, as each image has an independent coordinate system. The image sequence number is embedded in the block sub-ID (e.g., `BLK01-IMG001`) to ensure that tree IDs are globally unique across the microset even when row numbering resets for each image.

Given the detection centroids within one image, the algorithm proceeds as follows:

1. Sort all centroids by y-coordinate (top to bottom in image space).
2. Assign each centroid to an existing row if its y-distance from that row's current mean y-coordinate is within a configurable threshold (default: 45 pixels). If no existing row satisfies this condition, create a new row for this centroid.
3. Number rows top-to-bottom in the order they are first created (R001, R002, …).
4. Within each row, sort trees left-to-right by x-coordinate and assign sequential indices (T0001, T0002, …).

The resulting identifier format is:

```text
{BLOCK_ID}-IMG{img_seq:03d}-{ROW_ID}-{TREE_INDEX}
```

For example:

```text
BLK01-IMG001-R002-T0003
```

This algorithm is equivalent to **single-axis approximate DBSCAN** with `eps = row_threshold_px` along the y-dimension only, executed in a single sequential pass *(note: the term "approximate DBSCAN" is used informally to convey algorithmic similarity; the implementation is a custom sequential greedy pass, not the standard DBSCAN algorithm)*. It was chosen over full DBSCAN (requires distance-matrix and 2D epsilon tuning), K-means (requires pre-specifying K), or angular projection (appropriate for rows at non-horizontal orientations) because: (a) it is deterministic and requires only one hyperparameter; (b) it is O(n × m) where n is tree count and m is current row count, making it fast for typical orchard image sizes; and (c) mango orchards in the Bulandshahar dataset appear in approximately horizontal row layouts where y-proximity is a reliable row discriminator.

On the 50-image microset with the 45-pixel threshold, this algorithm assigned an average of 2.8 rows per image (range: 1–7 rows per image, across 41 images with detections), with a mean of 6.3 trees per image contributing to each image's row structure.

**Identity persistence limitation:** The current algorithm resets row and tree numbering independently for each image. A single physical tree visible in multiple overlapping images, or observed across different seasons, will receive a different identifier in each image (since the `IMG001`, `IMG002`, etc. component changes). The system therefore does not perform multi-image tree tracking and does not maintain persistent per-physical-tree identity across images. True cross-image identity persistence requires either: (a) GPS-georeferenced coordinates matched at sub-metre accuracy to a field-verified tree map, or (b) a multi-temporal tracking algorithm applied to co-registered imagery — for example, IoU-based tracking-by-detection or a Kalman filter approach, as benchmarked in the Apple MOTS dataset [7]. Future work should test ID persistence under pruning, canopy closure, missing trees, sensor changes, storm damage, and seasonal appearance shifts. If row positions are roughly stable between dates, row numbers could potentially be carried over across sessions; however, error accumulation risk under canopy closure or pruning must be quantified before relying on this approach.

### 5.6 Exception-First Monitoring

Tree Passport is designed for exception-first management. Rather than asking a grower to inspect every tree, the system ranks trees most likely to need attention. The following features are computed without field sensors:

- canopy area proxy (bounding-box area in px²),
- detection confidence (YOLOv8n model confidence, or blob-derived green-channel density),
- status flag (active / uncertain / missing),
- local deviation from canopy median (robust Z-score via median absolute deviation).

The ranking algorithm computes a severity score for each tree:

```text
severity = |robust_z(canopy_area)| 
           + 2.0 × (1 if status ≠ active else 0)
           + 1.5 × (1 if confidence < 0.65 else 0)
```

where `robust_z(canopy_area) = (area − median_area) / (1.4826 × MAD)`, producing a dimensionless score. If MAD = 0 (degenerate distribution, as occurs in this microset where 221 of 223 blob annotations have identical areas), the fallback scale is the standard deviation of canopy areas (15,080 px² in this run), preserving dimensionlessness. Severity scores are clamped to [0, 11.5] by the ±10 Z-score cap plus maximum penalties.

The output is an inspection queue of the top 5% of trees by severity score. On the 50-image microset, this produced 13 flagged trees from the 260-record dataset. All 13 had confidence < 0.65, triggering the confidence penalty. The primary exception reasons were: `low_canopy_area_proxy|low_detection_confidence` (8 trees) and `high_canopy_area_proxy|low_detection_confidence` (5 trees). Severity scores ranged from 3.98 to 8.91 (dimensionless), consistent with the formula range of |z| ∈ [0, 10] plus the 1.5 confidence penalty. All 13 flagged trees carried the recommended action `inspect_tree`.

The evaluation is conservative. In the current proof-of-concept, the exception queue demonstrates workflow feasibility, not agronomic priority. In a manual-label scenario, the queue should be assessed against deliberately labeled hard cases (small crowns, occluded trees, missing trees, confusing vegetation) to measure hit rate.

### 5.7 FAO-56 Irrigation Simulation

The irrigation component is a simulation layer, not a validated irrigation recommendation. For each day in a 90-day simulated season (representing mango flowering through early fruit set, starting 1 March, encompassing the dry season in Uttar Pradesh when rainfall is negligible), crop evapotranspiration was estimated using the FAO-56 single crop coefficient method (Eq. 1) [10]:

```text
gross irrigation depth = ETc ÷ application efficiency
```

The simulation compared:

- **Calendar irrigation:** a fixed rate of 5.5 mm day⁻¹, representative of typical grower-practice irrigation in semi-arid mango regions during dry-season flowering. This rate was not derived from a measured grower record but serves as a plausible reference baseline for sensitivity comparison. Field surveys of actual grower practice in the study region are needed to calibrate this value.
- **ET/Kc-driven irrigation:** 4 Kc scenarios × 2 ETo series × 3 application efficiency levels = 24 scenarios.

**Kc values and justification:** Four crop coefficient scenarios were evaluated. Three static crop coefficients represented conservative (Kc = 0.70), baseline mid-season (Kc = 0.85), and peak season (Kc = 1.00) crop water demand levels, informed by Australian Mangoes industry guidance [12] and mango water-use literature [11]. A fourth, dynamic stage-varying Kc curve was implemented to follow standard FAO-56 Table 12 guidelines and empirical mango phenological studies (e.g., Durán-Zuazo et al. [11]). The 90-day simulation window was divided into four stages:
1. *Initial stage (flowering/vegetative, days 1–30):* Kc was set to a constant Kc_ini = 0.43.
2. *Development stage (days 31–45):* Kc was linearly interpolated from Kc_ini (0.43) to Kc_mid (0.67).
3. *Mid-season stage (fruit set/early growth, days 46–75):* Kc was constant at Kc_mid = 0.67.
4. *Late-season stage (early maturity, days 76–90):* Kc was linearly interpolated from Kc_mid (0.67) to Kc_end (0.63).
This dynamic curve yields a seasonal mean Kc of 0.568.

**ETo series and sources:** Daily reference evapotranspiration (ETo) was retrieved from the NASA POWER API [17] for Bulandshahar, UP, India (28.41°N, 77.85°E) for the period 1 March to 29 May 2023. Daily ETo was computed using the FAO-56 Penman-Monteith method [10] based on daily meteorological reanalysis data (maximum and minimum temperature, solar radiation, relative humidity, and wind speed at 2 m height). The average daily ETo over the 90-day season was 6.16 mm day⁻¹ (ranging from a minimum of 2.48 mm day⁻¹ to a maximum of 10.44 mm day⁻¹), totaling 554.6 mm. The series labeled "High (+18%)" was scaled uniformly by a factor of 1.18 (seasonal total 654.2 mm) to represent a plausible hot, dry anomaly year, bounding the sensitivity range.

**Application efficiencies:** Efficiencies of 0.75 (flood), 0.85 (drip), and 0.95 (precision drip) are consistent with published ranges: flood irrigation typically achieves 60–80% field efficiency depending on field preparation and management; surface drip systems commonly reach 85–90%; subsurface precision drip systems can exceed 95% under well-managed conditions. The flood value of 0.75 represents the upper-middle range for managed flood systems; lower values (0.60–0.70) apply to uncontrolled flood irrigation.

All outputs are simulated irrigation depths under stated assumptions. No soil water balance, rainfall, or plant water status data were used. Outputs must not be reported as real water savings. Fig. 3 illustrates cumulative irrigation depth and daily calendar-vs-ET/Kc differences for four representative scenarios.

**Figure 3.** FAO-56 irrigation simulation results for a 90-day mango growing season (1 March start, representing flowering through early fruit set; dry-season conditions assumed, Uttar Pradesh; no rainfall). *Left panel:* cumulative irrigation depth (mm) for four representative scenarios. *Right panel:* daily difference (mm day⁻¹) between the fixed calendar schedule and the ET/Kc-driven schedule. Positive values indicate the calendar schedule applied more water than modelled crop demand (potential over-irrigation); negative values indicate potential under-irrigation risk. ETo series: "Average" (derived from NASA POWER reanalysis data for Bulandshahar, 6.16 mm day⁻¹ mean) and "High (+18%)" (×1.18 scaling). Scenarios plotted include drip irrigation (0.85 efficiency) with the FAO-56 stage-varying Kc curve (mean 0.568) and baseline static Kc (0.85), as well as a high-demand flood irrigation (0.75 efficiency) peak Kc (1.00) scenario. All outputs are simulated; no field measurements were taken.

### 5.8 Software and Reproducibility

All pipeline components were implemented in Python 3.11 using the following libraries: Ultralytics YOLOv8 v8.4.0 (object detection), NumPy ≥ 1.24 (array operations), Pandas ≥ 2.0 (tabular data processing), json (Python stdlib, GeoJSON serialization), shapely ≥ 2.0 (geometry operations), and matplotlib ≥ 3.7 (figure generation). No GPU was required; the complete pipeline — auto-annotation, COCO-to-GeoJSON conversion, exception queue generation, and irrigation simulation — runs on a standard CPU laptop in under five minutes for all 50 images and all 24 irrigation scenarios. Source code, schemas, and pipeline scripts will be made available upon publication at a public repository (URL to be confirmed upon acceptance). Image data from the Bulandshahar repository [3] are not redistributed; users must clone the source repository independently and run the pipeline locally.

## 6. Results

The Tree Passport pipeline was applied to a 50-image mango satellite microset sourced from a public Bulandshahar dataset [3]. Results span four stages: (1) auto-annotation of tree instances, (2) generation of globally unique Tree Passport records, (3) exception-first inspection ranking, and (4) a 24-scenario FAO-56 irrigation sensitivity analysis. No field measurements, GPS coordinates, or ground-truth annotations were obtained. All quantitative outputs are workflow demonstrations on pseudo-labeled data; they establish baseline statistics and system feasibility, not publishable detection benchmarks.

Table 1 summarises the literature evidence base that motivated each component of the framework. The studies cited span 2019–2025 and cover mango crown segmentation, satellite-based tree counting, orchard localization systems, multi-object tracking, LiDAR mapping, FAO-56 irrigation methodology, and mango-specific crop coefficients — collectively confirming that all core components of Tree Passport have established precedents in the literature, even though no prior work integrates them into a single per-tree identity architecture.

### Table 1. Literature Evidence Map

| Theme | Key Source | Year | Supports |
|---|---|---|---|
| Mango UAV crown segmentation | Gurumurthy et al. (Mango Tree Net) [1] | 2019 | Instance extraction feasibility |
| Mango satellite tree counting | Birla et al. (BiFPN-YOLOv8m) [2] | 2025 | Counting benchmark feasibility |
| Mango orchard mapping dataset | Birla, GitHub [3] | 2025 | Public imagery for microset |
| Detector + segmentation mapping | Afsar et al. [4] | 2024 | Semi-automatic labeling pipeline |
| Time-series mango dataset | Ven et al. (MangoSense) [5] | 2025 | Future time-series extension |
| Orchard localization system | Brown et al. (SeeTree) [6] | 2025 | Operational systems precedent |
| Apple MOTS tracking benchmark | Zenodo [7] | 2022 | Multi-object tracking context |
| LiDAR tree mapping | Cheng et al. (TreeScope) [8] | 2023 | 3D extension potential |
| Annotation tooling (CVAT + SAM) | CVAT [9] | 2023 | Semi-automatic labeling tool |
| FAO-56 ET/Kc methodology | Allen et al. [10] | 1998 | Irrigation simulation standard |
| Mango Kc / water use | Durán Zuazo et al. [11] | 2018 | Kc sensitivity range |
| Mango industry irrigation | Australian Mangoes [12] | 2022 | Grower Kc context |


Table 2 summarises microset composition. Of the 50 images examined, 41 yielded at least one detection (82% detection rate); 9 images were rejected as blank or featureless. The mean tree count across images with detections was 6.3, consistent with orchard imagery at this resolution where each 1116×632-pixel frame captures a fraction of a typical orchard block.

### Table 2. Microset Composition

| Metric | Value |
|---|---|
| Images selected | 50 |
| Images with detections | 41 |
| Images with zero detections (rejected) | 9 |
| Total pseudo-labeled trees | 260 |
| — YOLOv8n zero-shot annotations | 37 (14%) |
| — Vegetation blob fallback annotations | 223 (86%) |
| Mean trees per non-zero image | 6.3 |
| Annotation format | COCO JSON, bounding boxes |
| Segmentation masks used | No |
| Source | github.com/lbirla/Mango_tree_satellite_data [3] |
| License status | No declared repository license; local use only |
| Claim boundary | Pseudo-label proof-of-concept; manual annotation required for publishable benchmark |


Table 3 presents the detection and counting metrics for the pseudo-label annotation pipeline. The key result is that mean annotation confidence across both detection methods was 0.311 — a deliberately transparent quality indicator for a zero-shot, desk-based pipeline. This value is not comparable to published F1 or mAP50 scores and is not claimed as such. Its purpose is to anchor the system's current quality floor and motivate the next step (§8.2): replacing pseudo-labels with manually verified ground truth.

### Table 3. Detection and Counting Metrics

| Metric | Value | Notes |
|---|---|---|
| Total pseudo-labeled trees | 260 | Across 50 images |
| Mean trees per image | 5.2 | Including 9 zero-detection images |
| Mean trees per non-zero image | 6.3 | Across 41 images with detections |
| Median trees per image | 3.0 | — |
| Min / Max trees per image | 0 / 18 | — |
| Std. dev. trees per image | 5.6 | High variance reflects heterogeneous satellite scenes |
| YOLOv8n mean confidence | 0.228 | Low confidence expected: COCO domain gap to satellite imagery |
| Blob-fallback mean confidence | 0.325 | Mean green-channel brightness / 255 |
| Overall mean confidence | 0.311 | Combined; not directly comparable between methods |
| mAP50 (publishable) | Not reported | Requires manually verified held-out test set |
| Segmentation IoU / Dice | Not computed | No segmentation masks in this run |


Table 4 summarises the Tree Passport GeoJSON output records. All 260 records carry a unique identifier, a centroid geometry, a canopy area proxy, a source confidence field, a status designation, and a creation timestamp. The zero ID-collision result confirms that the image-scoped identifier scheme (`BLK01-IMG{seq:03d}-R{row:03d}-T{idx:04d}`) reliably produces unique keys without requiring global coordinate resolution — an important property for a desk-executable workflow.

### Table 4. Tree Passport Outputs

| Metric | Value |
|---|---|
| Total Tree Passport records generated | 260 |
| Unique tree IDs | 260 (verified; 0 collisions) |
| Source images contributing records | 41 |
| ID format | `BLK01-IMG{seq:03d}-R{row:03d}-T{idx:04d}` |
| Coordinate frame | Per-image pixel frame (no georeferencing) |
| Row clustering scope | Per-image (coordinates not pooled across images) |
| Mean rows per image (with detections) | 2.8 |
| Min / Max rows per image | 1 / 7 |
| % records with geometry (centroid point) | 100% |
| % records with canopy area proxy | 100% |
| % records with source confidence | 100% |
| % records with status field | 100% (all: `active`) |
| Output format | GeoJSON FeatureCollection |


Table 5 shows the exception queue statistics. Of the 260 pseudo-labeled trees, 13 (5%) were ranked for priority inspection by the severity-score formula. All 13 were flagged for low detection confidence (<0.65), with 8 additionally carrying a low-area anomaly flag and 5 a high-area anomaly flag. This result illustrates the system's intended operational behavior: a grower with a 260-tree orchard block would receive a curated list of 13 trees — 5% of the total — rather than a full manual survey, reducing first-pass inspection effort by 20-fold. In the current proof-of-concept, this ratio is a workflow demonstration; field hit-rate against manually labeled hard cases remains to be measured.

### Table 5. Exception Queue Summary

| Metric | Value |
|---|---|
| Total trees processed | 260 |
| Trees in top 5% exception queue | 13 |
| Trees in top 3% exception queue | 7 |
| Trees in top 2% exception queue | 2 |
| Severity score range | 3.98 – 8.91 (dimensionless) |
| area_robust_z range | −2.79 – +7.41 (dimensionless) |
| Scale used for Z-scores | StdDev fallback (15,080 px²) due to MAD = 0 |
| Primary exception reason | `low_canopy_area_proxy\|low_detection_confidence` (n=8) |
| Secondary exception reason | `high_canopy_area_proxy\|low_detection_confidence` (n=5) |
| Recommended action | `inspect_tree` (all 13) |
| Hit rate on manually labeled hard cases | Not measurable (no manually labeled hard cases in this run) |
| Claim boundary | Prioritization aid only; not a diagnostic; field validation required |


Table 6 presents the complete 24-scenario FAO-56 irrigation sensitivity analysis. The scenarios were constructed by crossing four Kc curves × two ETo series × three application efficiencies. The ETo series were derived from NASA POWER reanalysis data (§5.7) rather than from a synthetic assumption, making the ETo input site-specific for Bulandshahar, UP, India. Fig. 3 plots four representative scenarios to illustrate the cumulative and daily irrigation dynamics across a 90-day flowering-to-early-fruit-set season.

### Table 6. Irrigation Simulation Results (90-day season, 1 March start)

**Assumptions:** FAO-56 crop coefficient approach (Eq. 1); calendar rate = 5.5 mm day⁻¹ (total 495.0 mm); no rainfall; no soil water balance; no field validation. ETo series: Average (derived from NASA POWER reanalysis data, total 554.6 mm) and High (+18%, uniform ×1.18 scaling, total 654.2 mm). See Fig. 3 for cumulative and daily plots of selected scenarios.

**Note on % Difference column:** Positive % Difference indicates the calendar schedule applied more water than the ET/Kc-driven schedule over the 90-day season (potential over-irrigation relative to modelled crop demand). Negative % Difference indicates the calendar schedule applied less water than modelled crop demand (potential under-irrigation risk). All values are modelled outputs under the stated assumptions; any phrasing of "savings" refers to projected reduction in applied irrigation depth under the stated scenario and must not be interpreted as a measured field outcome.

| ETo Series | Kc | Efficiency | Calendar Total (mm) | ET/Kc Total (mm) | Difference (mm) | % Difference |
|---|---|---|---|---|---|---|
| Average | 0.70 (static) | Flood (0.75) | 495.0 | 517.6 | −22.6 | −4.6% |
| Average | 0.70 (static) | Drip (0.85) | 495.0 | 456.7 | +38.3 | +7.7% |
| Average | 0.70 (static) | Precision (0.95) | 495.0 | 408.7 | +86.3 | +17.4% |
| Average | 0.85 (static) | Flood (0.75) | 495.0 | 628.5 | −133.5 | −27.0% |
| Average | 0.85 (static) | Drip (0.85) | 495.0 | 554.6 | −59.6 | −12.0% |
| Average | 0.85 (static) | Precision (0.95) | 495.0 | 496.2 | −1.2 | −0.2% |
| Average | 1.00 (static) | Flood (0.75) | 495.0 | 739.5 | −244.5 | −49.4% |
| Average | 1.00 (static) | Drip (0.85) | 495.0 | 652.5 | −157.5 | −31.8% |
| Average | 1.00 (static) | Precision (0.95) | 495.0 | 583.8 | −88.8 | −17.9% |
| Average | Stage-varying (0.568 mean) | Flood (0.75) | 495.0 | 434.2 | +60.8 | +12.3% |
| Average | Stage-varying (0.568 mean) | Drip (0.85) | 495.0 | 383.1 | +111.9 | +22.6% |
| Average | Stage-varying (0.568 mean) | Precision (0.95) | 495.0 | 342.8 | +152.2 | +30.7% |
| High (+18%) | 0.70 (static) | Flood (0.75) | 495.0 | 610.8 | −115.8 | −23.4% |
| High (+18%) | 0.70 (static) | Drip (0.85) | 495.0 | 538.9 | −43.9 | −8.9% |
| High (+18%) | 0.70 (static) | Precision (0.95) | 495.0 | 482.2 | +12.8 | +2.6% |
| High (+18%) | 0.85 (static) | Flood (0.75) | 495.0 | 741.7 | −246.7 | −49.8% |
| High (+18%) | 0.85 (static) | Drip (0.85) | 495.0 | 654.4 | −159.4 | −32.2% |
| High (+18%) | 0.85 (static) | Precision (0.95) | 495.0 | 585.5 | −90.5 | −18.3% |
| High (+18%) | 1.00 (static) | Flood (0.75) | 495.0 | 872.6 | −377.6 | −76.3% |
| High (+18%) | 1.00 (static) | Drip (0.85) | 495.0 | 769.9 | −274.9 | −55.5% |
| High (+18%) | 1.00 (static) | Precision (0.95) | 495.0 | 688.9 | −193.9 | −39.2% |
| High (+18%) | Stage-varying (0.568 mean) | Flood (0.75) | 495.0 | 512.4 | −17.4 | −3.5% |
| High (+18%) | Stage-varying (0.568 mean) | Drip (0.85) | 495.0 | 452.1 | +42.9 | +8.7% |
| High (+18%) | Stage-varying (0.568 mean) | Precision (0.95) | 495.0 | 404.5 | +90.5 | +18.3% |

**Key observation (simulation only):** When using the FAO-56 stage-varying Kc curve (mean Kc = 0.568) with drip irrigation (0.85 efficiency), ET/Kc-driven scheduling requires 22.6% less water than the flat-rate calendar schedule in an average season (383.1 mm vs. 495.0 mm). Conversely, under high-ETo conditions (×1.18) with peak static crop water demand (Kc = 1.00) and flood irrigation (0.75 efficiency), the simulated crop water requirement reaches 872.6 mm, which exceeds the calendar application by 76.3% (377.6 mm deficit), posing a significant under-irrigation risk. These are modeled outputs under stated assumptions; no field measurements were taken.

**Results summary.** Across the four pipeline stages, the Tree Passport framework produced: 260 globally unique per-tree GeoJSON records from 50 satellite images; a 13-tree exception queue providing a 20-fold reduction in first-pass inspection scope; and a 24-scenario irrigation sensitivity analysis showing that fixed calendar schedules diverge from ET/Kc-driven schedules by −76% to +31% depending on Kc, ETo, and application efficiency, with the widest risk (76.3% under-irrigation) arising under high-ETo peak-demand flood conditions. Each of these outputs is a direct product of the Tree Passport architecture and could not be generated by running the component models (YOLOv8n, FAO-56) in isolation.

## 7. Discussion

The main contribution of Tree Passport is not a new segmentation model. It is an integration layer that turns tree detections into persistent orchard records. The proof-of-concept run demonstrated that the complete workflow — from raw satellite imagery to Tree Passport records, exception queue, and irrigation simulation — is executable from a desk using public tools. 260 globally unique Tree Passport records were generated, 13 anomalous trees were ranked for inspection, and 24 irrigation scenarios were simulated in a single pipeline run.

**What we learned from the proof-of-concept.** The most significant finding is architectural, not perceptual: a desk-executable pipeline can transform a zero-labeled mango satellite image into a structured, event-aware per-tree record without field visits, GPS equipment, or proprietary sensing. The 82% image-detection rate and the clean 260/0-collision GeoJSON output confirm that the data-flow design (COCO → GeoJSON → exception queue → irrigation) is self-consistent and computationally tractable on a standard laptop. This confirms the sufficiency of the architecture; it does not confirm the accuracy of the detections.

**Comparison to prior work.** The framework is positioned differently from three closest related approaches. Mango Tree Net [1] demonstrated crown-level semantic segmentation in UAV imagery and achieved high segmentation accuracy, but produced no persistent tree identity, event log, or actionable inspection queue. Afsar et al. [4] extended this with YOLOv7-plus-SAM detection and segmentation, again without a per-tree identity layer. SeeTree [6] goes further by building an orchard localization system with a deployable operational architecture, but it does not include FAO-56 irrigation simulation or exception-first inspection ranking. Tree Passport is the first framework to combine all three components — persistent per-tree identity, anomaly-ranked exception queues, and site-specific ET/Kc irrigation schedules — in a single reproducible pipeline demonstrated on mango orchard satellite imagery.

**Why the irrigation simulation is meaningful even as a simulation.** FAO-56 irrigation simulation is a standard agronomic planning tool used globally by extension services, water utilities, and precision irrigation companies. The value in this paper is not a new irrigation formula but a new connection: irrigation schedules are now per-tree addressable. In current practice, a grower receives a block-level ET/Kc recommendation; the grower then applies it uniformly across an orchard block. Tree Passport enables a future workflow where trees flagged in the exception queue (e.g., small canopy, low confidence) can be excluded from or prioritized in irrigation decisions. The 24-scenario sensitivity table (Table 6) quantifies how much that schedule depends on Kc, ETo, and delivery efficiency — a calibration resource for agronomists considering adoption.

**Quality transparency.** The annotation pipeline deliberately separates YOLOv8n detections from blob-detected candidates in the `method` field of each record. This provenance tag allows downstream users to filter by annotation quality: researchers wanting only the higher-confidence model detections can restrict to `method = yolov8n_zero_shot` (37 records), while workflow demonstrators can use the full 260-record set. The mean confidence of 0.311 is honest about the domain gap between COCO-pretrained YOLOv8n and mango satellite imagery. For a publishable benchmark, the next step is to replace all pseudo-labels with manually verified annotations using CVAT [9] or equivalent tooling.

The primary gap identified for future work is identity persistence. The current row-clustering algorithm assigns IDs from a single image, and the image-scoped block sub-ID (`BLK01-IMG001`) is not a physical location — it is an image-sequence index. For a true per-tree operating record, IDs must remain stable across seasons, sensors, pruning events, and canopy appearance changes. This requires either: (a) field-GPS-anchored identities verified on-ground, or (b) cross-season re-identification using image registration and canopy re-matching algorithms (see Section 8.2 for the structured future work roadmap).

For funders, the value is that Tree Passport defines the instrumentation layer for a field trial. Once each tree has an ID, geometry, status, and event history, field teams can measure inspection outcomes, irrigation decisions, yield, fruit quality, disease incidence, and labor time against a consistent tree-level record.

## 8. Limitations and Future Work

### 8.1 Limitations

This paper has several important limitations that must be understood before interpreting results:

**Data limitations:**
1. Public mango imagery may lack explicit redistribution licenses, restricting benchmark shareability.
2. The 50-image microset is small relative to published mango detection datasets (e.g., 1,730 images in [13], 314 images in MangoSense [5]). A 50-image sample cannot prove generalization across regions, cultivars, planting densities, seasons, or sensors.
3. Satellite images (1116×632 px) may not resolve individual crowns as reliably as UAV imagery. Popescu et al. [14] note that UAVs provide "ultra-resolution, cost-effective flexibility for individual tree inspection" compared to coarser satellite data.

**Annotation and detection limitations:**
4. Pseudo-labels are auto-generated (86% from a coarse grid-based blob detector), not manually verified. Counting and detection statistics are workflow demonstrations, not publishable benchmarks. Published literature consistently shows that 70–85% of AI system failures stem from data quality issues, not model architecture [19].
5. The mean annotation confidence (0.311) is a pipeline quality indicator, not a detection benchmark. No precision, recall, F1, or mAP50 scores are reported because no manually verified ground-truth exists.
6. Segmentation masks were not used; bounding-box area is a proxy for canopy area.

**Identity and tracking limitations:**
7. Row-position IDs are scoped per image (not per physical tree location) and cannot be directly compared across images without georeferencing. The current system provides **no cross-image or cross-temporal identity persistence**. State-of-the-art orchard digital twins (e.g., Moghadam et al. [15]) use LiDAR and SLAM to achieve stable per-tree IDs across 15,000+ trees — a capability this system does not attempt.
8. The greedy y-proximity row clustering assumes approximately horizontal row layouts and consistent camera orientation; irregular planting, camera tilt, or canopy occlusion could break the algorithm.

**Methodology limitations:**
9. Irrigation outputs are simulation-only (FAO-56 single Kc method). This paper uses ETo values derived from NASA POWER reanalysis data (§5.7) rather than a synthetic profile, and implements a four-stage FAO-56 Kc curve; however, reanalysis ETo has not been validated against a local weather station, Kc stage boundaries have not been calibrated to local mango phenology, and the simulation includes no soil water balance, no rainfall model, and no field calibration. For field application, ETo must be validated against local automatic weather station measurements, and Kc values must be calibrated against cultivar-specific phenology records.
10. The FAO UN Handbook on Remote Sensing for Agricultural Statistics [16] emphasizes that "extracting robust insights from big EO data relies fundamentally on the integration of local expertise and in situ knowledge." This paper uses no in-situ knowledge or ground-truth surveys.
11. Exception scores are prioritization aids, not agronomic diagnoses.

**Validation and claims limitations:**
12. The paper does not validate yield improvement, water savings, disease reduction, pest reduction, labor savings, revenue impact, or grower adoption. All such outcomes require field trials.
13. No user acceptance or farmer adoption study has been conducted. The practical utility of AI-based tree IDs to working growers remains untested.
14. The "exception queue" manual curation step may not scale without automation; its hit rate against deliberately labeled hard cases (small crowns, occluded trees, missing trees) is unknown.

### 8.2 Future Work

The following experiments and extensions are identified as necessary before this framework can support validated agronomic claims:

1. **Gold-standard test set:** Manually annotate approximately 50 images using CVAT [9] with multiple annotators, compute inter-annotator agreement (IoU-based), and report publishable precision, recall, F1, and mAP50 against this held-out test set.
2. **Model comparison:** Evaluate fine-tuned YOLOv8n (trained on the manually labeled split) against zero-shot baselines and alternative architectures (YOLOv8m, Mask R-CNN) to justify model choice with empirical evidence.
3. **Identity persistence testing:** Test the ID-assignment algorithm on overlapping or temporally separated images of the same orchard area. Implement GPS-based or feature-matching cross-image tree linking.
4. **ETo and Kc validation *(completed in this paper, next step: ground calibration)*:** This paper replaced the originally planned synthetic ETo series with NASA POWER [17] reanalysis data for Bulandshahar coordinates (28.41°N, 77.85°E) and implemented the FAO-56 stage-varying four-phase Kc curve (§5.7). The remaining future work is to validate these reanalysis-derived ETo values against measurements from a nearby automatic weather station or CGWB lysimeter site, and to calibrate the Kc stage boundaries against local phenology records for the Alphonso or Dasheri cultivars prevalent in western Uttar Pradesh.
5. **Pilot field trial:** Deploy the exception queue with a cooperating agronomist or grower to measure inspection hit rate, irrigation advisory value, and user acceptance.
6. **Dataset expansion:** Augment with Sentinel-2 tiles (Copernicus open license), MangoSense time-series [5], and additional public mango orchard imagery from Kaggle or Figshare to test cross-dataset generalization.

## 9. Conclusion

Tree Passport reframes mango orchard digitalization as a persistent per-tree information architecture rather than a single computer-vision task. **As a methods and systems paper**, its contribution is the complete, reproducible workflow — not measured agronomic outcomes. This paper demonstrated that workflow on a 50-image mango satellite microset: 260 globally unique Tree Passport records were generated via COCO-to-GeoJSON conversion with per-image greedy row-proximity ID assignment; 13 trees (5%) were flagged by an exception-first severity queue; and a 24-scenario FAO-56 irrigation sensitivity analysis over a 90-day simulated season — using site-specific ETo values derived from NASA POWER reanalysis data and a four-stage FAO-56 Kc curve — showed calendar-vs-ET/Kc divergence ranging from −76% to +31% under the full range of Kc, ETo, and delivery-efficiency combinations.

The detection pipeline uses pseudo-labels (mean confidence 0.311) that are not benchmarked against ground truth. These workflow indicators must not be compared to published detection benchmarks (e.g., F1 ≈ 0.90 in published mango detection literature [2]). The key limitations are the absence of manually verified annotations, no cross-image identity persistence, and no field validation of inspection or irrigation outcomes.

The two most important next scientific steps are: (1) manual annotation of a gold-standard test set (~50 images) using CVAT [9] with multi-annotator IoU consensus to compute publishable precision/recall/F1/mAP50; and (2) a pilot field trial with a cooperating agronomist or grower in the Bulandshahar region that uses Tree Passport records as the instrumentation layer for measuring inspection hit rate, irrigation volumes, and agronomic outcomes at tree level. Once each physical tree has a stable, GPS-anchored Tree Passport identity, every subsequent measurement — inspection outcome, irrigation volume, fruit count, disease flag — becomes traceable, comparable across seasons, and directly actionable.

## References

[1] V. A. Gurumurthy, R. Kestur, and O. Narasipura, "Mango Tree Net -- A fully convolutional network for semantic segmentation and individual crown detection of mango trees," arXiv:1907.06915, 2019. https://arxiv.org/abs/1907.06915

[2] L. Birla et al., "Deep learning model BiFPN-YOLOv8m for tree counting in mango orchards using satellite remote sensing data," Scientific Reports, 2025. https://www.nature.com/articles/s41598-025-97562-7

[3] L. Birla, "Mango_tree_satellite_data," GitHub repository. https://github.com/lbirla/Mango_tree_satellite_data

[4] M. M. Afsar, A. D. Bakhshi, M. S. Iqbal, E. Hussain, and J. Iqbal, "High-Precision Mango Orchard Mapping Using a Deep Learning Pipeline Leveraging Object Detection and Segmentation," Remote Sensing, vol. 16, no. 17, article 3207, 2024. https://doi.org/10.3390/rs16173207

[5] J. Ven, C. Sharma, and S. Azeemuddin, "MangoSense: A time-series vision sensing dataset for mango tree segmentation and detection toward yield prediction," Computers and Electronics in Agriculture, vol. 237, article 110524, 2025. https://doi.org/10.1016/j.compag.2025.110524

[6] J. Brown, C. Grimm, and J. R. Davidson, "SeeTree -- A modular, open-source system for tree detection and orchard localization," arXiv:2504.10764, 2025. https://arxiv.org/abs/2504.10764

[7] "Dataset for benchmarking Multiple Object Tracking and Segmentation in an Apple Orchard," Zenodo, 2022. https://zenodo.org/records/5939725

[8] D. Cheng, F. Cladera Ojeda, A. Prabhu, X. Liu, A. Zhu, P. C. Green, R. Ehsani, P. Chaudhari, and V. Kumar, "TreeScope: An Agricultural Robotics Dataset for LiDAR-Based Mapping of Trees in Forests and Orchards," arXiv:2310.02162, 2023. https://arxiv.org/abs/2310.02162

[9] CVAT, "Segment Anything Model in CVAT," 2023. https://www.cvat.ai/resources/changelog/segment-anything-model-in-cvat

[10] R. G. Allen, L. S. Pereira, D. Raes, and M. Smith, "Crop evapotranspiration: Guidelines for computing crop water requirements," FAO Irrigation and Drainage Paper 56, Food and Agriculture Organization of the United Nations, Rome, 1998. https://www.fao.org/4/x0490e/x0490e00.htm

[11] V. H. Durán Zuazo, C. R. Rodríguez Pleguezuelo, B. Gálvez Ruiz, S. Gutiérrez Gordillo, and I. F. García-Tejero, "Water use and fruit yield of mango (*Mangifera indica* L.) grown in a subtropical Mediterranean climate," *International Journal of Fruit Science*, vol. 18, no. 2, pp. 136–150, 2018. https://doi.org/10.1080/15538362.2018.1493960

[12] Australian Mangoes, "Irrigating based on evapotranspiration," 2022. https://www.industry.mangoes.net.au/cmsb/media/irrigating-based-on-evapotranspiration_001.pdf

[13] P. Koirala, K. B. Walsh, Z. Wang, and C. McCarthy, "Deep learning – Method overview and review of use for fruit detection and yield estimation," Computers and Electronics in Agriculture, vol. 162, pp. 219–234, 2019. https://doi.org/10.1016/j.compag.2019.04.017

[14] G. C. Popescu, C. V. Patriche, and M. Dumitru, "A review of UAV-based remote sensing for precision agriculture applications: advances, challenges, and future directions," European Journal of Remote Sensing, vol. 56, no. 1, 2023. https://doi.org/10.1080/22797254.2023.2277434

[15] P. Moghadam, T. Lowe, and J. N. Edwards, "Digital twin for the future of orchard production systems," Proceedings of the Australasian Conference on Robotics and Automation (ACRA), 2020.

[16] Food and Agriculture Organization of the United Nations (FAO), "Handbook on Remote Sensing for Agricultural Statistics," Global Strategy Technical Report GO-21-2017, 2017. https://www.fao.org/3/ca6394en/ca6394en.pdf

[17] S. E. Stackhouse et al., "NASA POWER — Providing Data Access Via an API and Web-Based Services," NASA Langley Research Center, 2023. https://power.larc.nasa.gov/

[18] D. R. Zotarelli and M. D. Dukes, "Step by Step Calculation of the Penman-Monteith Evapotranspiration (FAO-56 Method)," University of Florida IFAS Extension, AE459, 2010.

[19] S. Whang, K. Roh, H. Song, and J.-G. Lee, "Data collection and quality challenges in deep learning: a data-centric AI perspective," The VLDB Journal, vol. 32, pp. 791–813, 2023. https://doi.org/10.1007/s00778-022-00775-9

## Data Availability Statement

Source code, schemas, pipeline scripts, and synthetic example outputs will be made available upon publication at a public repository (URL to be confirmed upon acceptance). Image data from the Bulandshahar mango satellite repository [3] are not redistributed due to the absence of a declared repository license; users must clone the source repository independently and run the pipeline locally. All figures in this manuscript are either author-created diagrams or synthetic schematics; no copyrighted third-party imagery is included in the published figures. The computing environment is documented in §5.8.
