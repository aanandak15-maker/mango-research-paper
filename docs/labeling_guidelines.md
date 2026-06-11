# Mango Orchard Tree Passport: Bounding Box and Canopy Annotation Guidelines
## Version 1.0 (Gold-Standard Protocol)

This document establishes the official annotation protocol for generating the **Gold-Standard Test Set** (50 images) and the training dataset for the Tree Passport framework. Adhering to these guidelines ensures data quality, consistency, and reproducibility, directly addressing concerns regarding the reliability of automatic pseudo-labeling.

---

## 1. Study Design and Gold-Standard Test Set

To provide a rigorous, un-biased assessment of the tree detection and counting models, a **Gold-Standard Test Set** must be created. This test set is completely held out from training or pseudo-labeling.

### 1.1 Sampling Strategy
- **Sample Size:** 50 high-resolution satellite/aerial image tiles (minimum 256×256 pixels each).
- **Selection Bias Mitigation:** Random spatial sampling across the study area (Bulandshahar, UP, India) to cover varying planting densities, tree ages, and backgrounds (bare soil, intercropped fields, weeds).
- **Exclusion Criteria:** Images with > 10% cloud cover, severe shadow occlusion, or motion blur that prevents human identification of individual tree crowns.

### 1.2 Multi-Annotator Setup
- **Annotators:** Minimum of three (3) independent annotators.
- **Independence:** Annotators must label the 50 images in isolation without viewing other annotators' labels or the model's pseudo-labels.

---

## 2. Class Definition and Target Selection

### 2.1 Primary Class
- **Label Name:** `mango_tree`
- **Definition:** Any distinct woody perennial mango tree crown (*Mangifera indica*), including young saplings and mature senesced trees, showing active green canopy or structural branching characteristic of the species.

### 2.2 Excluded Classes
- Do not label:
  - Shrubs, weeds, or general herbaceous cover.
  - Windbreaks, eucalyptus, or other non-mango forest trees bordering the orchard.
  - Irrigation channels, buildings, farm equipment, or bare soil.

---

## 3. Bounding Box and Annotation Rules

### 3.1 Tight Fitting Bounding Boxes
Draw a single, axis-aligned bounding box around each mango tree crown. The box must be drawn tightly, touching the outermost green leaves of the canopy. Do not include excess surrounding soil or shadows unless they cannot be visually separated.

```text
[Incorrect: Too Loose]      [Incorrect: Too Tight]      [Correct: Tight fit]
   +---------------+             +---+                       +---------+
   |   .-------.   |             | . |                       | .-------. |
   |  /         \  |             |/ \|                       |/         \|
   |  \         /  |             |\ /|                       |\         /|
   |   '-------'   |             | ' |                       | '-------' |
   +---------------+             +---+                       +---------+
```

### 3.2 Touching and Overlapping Canopies
In mature orchards, canopies often touch or overlap. Annotators must follow these separation rules:
1. **Distinct Canopies:** If two adjacent crowns have clearly identifiable centers (trunks, peaks, or radial branching patterns), label them as **two separate boxes**, even if their boundaries overlap. Draw the boxes to cover the estimated extent of each tree.
2. **Indistinguishable Canopies (Clustering):** If canopies are completely merged and individual centers cannot be visually resolved, group them into a single box, and mark the metadata attribute `"iscrowd": 1`.

### 3.3 Border and Partial Trees
- Label trees that are cut off by the image boundary **only if at least 50% of the canopy area is visible**.
- If less than 50% of the canopy is visible, omit the label to avoid introducing partial-object noise to the detector.

### 3.4 Young and Stunted Trees
- Label young saplings (canopy diameter < 2 meters) if they are clearly structured in the orchard row pattern.
- If a sapling has lost all leaves and only a bare trunk is visible, do not label it as `mango_tree`.

---

## 4. Multi-Annotator Consensus and Quality Control

### 4.1 Inter-Annotator Agreement (IAA)
Before merging labels, compute the **Intersection over Union (IoU)** for all overlapping boxes between annotators $A$ and $B$:

$$\text{IoU} = \frac{\text{Area}(A \cap B)}{\text{Area}(A \cup B)}$$

- **Consensus Match:** Bounding boxes from different annotators are matched if their $\text{IoU} \ge 0.50$.
- **Disagreement:** If an object is labeled by only one annotator, or the IoU of overlapping boxes is $< 0.50$, the object is flagged for expert reconciliation.

### 4.2 Expert Reconciliation Workflow
A senior agronomist or lead remote-sensing analyst reviews all flagged disagreements:
1. **False Positives/Negatives:** Resolve cases where annotators disagree on the presence of a tree.
2. **Boundary Adjustments:** Correct boxes where the overlap is low due to inconsistent boundary drawing.
3. The reconciled dataset is saved as the final **Consensus Gold-Standard Test Set** (`mango_test_gold_v1.json`).

### 4.3 Quality Gates
The dataset is approved only if:
- Pairwise Inter-Annotator Agreement (mean IoU of matched boxes) is $\ge 0.85$.
- Bounding box count discrepancies between annotators are $< 5\%$.

---

## 5. Tooling and Export

### 5.1 CVAT Setup
- Use the **Computer Vision Annotation Tool (CVAT)** (v2.4 or later).
- Configure the task with the single label `mango_tree`.
- Add mandatory image-level metadata attributes:
  - `annotator`: [Name of annotator]
  - `confidence_rating`: [High, Medium, Low]
  - `has_occlusion`: [True, False]

### 5.2 COCO JSON Export Requirements
All annotations must be exported in the standard **COCO Dataset Format** with the following structures:
- `categories`: `[{"id": 1, "name": "mango_tree", "supercategory": "crop"}]`
- `images`: Includes `id`, `width`, `height`, `file_name`, and metadata fields (`latitude`, `longitude`, `date_acquired`).
- `annotations`: Includes `id`, `image_id`, `category_id`, `bbox` (in `[x_min, y_min, width, height]` pixel coordinates), `area`, and `iscrowd`.

---

## 6. Versioning and Freeze Procedures

1. **Releases:** Save the reconciled annotation file in the `data/gold_standard/` directory.
2. **Naming Convention:** `mango_gold_test_v[MAJOR].[MINOR].json` (e.g., `mango_gold_test_v1.0.json`).
3. **Immutability:** Once a version is frozen and used for evaluation in a manuscript, the file must be marked as read-only. Any subsequent correction must increment the minor version and document the specific changes in a changelog.
