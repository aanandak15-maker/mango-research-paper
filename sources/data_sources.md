# Candidate Data Sources

Search and metadata check date: 2026-06-09

## Primary Mango Dataset Candidate

### Mango_tree_satellite_data

- URL: https://github.com/lbirla/Mango_tree_satellite_data
- Repository status: public GitHub repository
- GitHub API license field: `null`
- GitHub API image count observed: 475 `.jpg` files at repository root
- README description: high-resolution visible-range remote-sensing images from Bulandshahar, Uttar Pradesh, India
- Image resolution stated in README: 1162 x 632
- Varieties mentioned in README: Alphonso, Dasheri, Langra, Chausa
- Best use: private/local proof-of-concept, citation-backed micro-labeling experiment, and reproducible pipeline development if license constraints are documented
- Caution: because no license is declared, do not redistribute images or derived labels publicly without permission or legal review

Recommended handling:

1. Use this dataset for local feasibility work.
2. Publish code, schemas, and instructions separately from the images.
3. If a public benchmark is required, request permission from the repository owner or create labels over a source with an explicit open license.

## Secondary Benchmark / Robustness Sources

### Apple MOTS

- URL: https://zenodo.org/records/5939725
- Reported contents: 86,000 apple instances and 1,700 MOTS-style annotated frames
- Best use: orchard object segmentation/tracking robustness tests
- Caution: apple instances are not mango tree crowns, so this is not a direct mango validation source

### TreeFinder

- URL: https://openreview.net/forum?id=BH2miB6Smc
- Reported contents: NAIP RGBNIR imagery at 0.6 m resolution with pixel-level labels across 23,000+ hectares in 48 U.S. states
- Best use: remote-sensing benchmark design inspiration and possible model robustness testing
- Caution: dead-tree mapping in U.S. forests is different from living mango orchard mapping

### TreeScope

- URL: https://arxiv.org/abs/2310.02162
- Project URL: https://treescope.org/
- Reported contents: LiDAR, IMU, GPS, RGBD, thermal data, manually annotated tree-stem labels, and tree-diameter measurements
- Best use: optional 3D mapping extension for stem localization and diameter-related Tree Passport fields
- Caution: verify license before use in commercial or funder-facing contexts

## Method / Literature Sources Without Direct Data Reuse

### Mango Tree Net

- URL: https://arxiv.org/abs/1907.06915
- Best use: mango-specific evidence that UAV imagery can support crown segmentation and individual crown detection
- Caution: preprint; use as feasibility evidence, not as proof of Tree Passport operational performance

### High-Precision Mango Orchard Mapping

- URL: https://www.mdpi.com/2072-4292/16/17/3207
- Best use: supports YOLO + SAM-style canopy delineation workflow
- Caution: UAV-oriented; performance may not transfer to satellite data

### MangoSense

- URL: https://dl.acm.org/doi/10.1016/j.compag.2025.110524
- Best use: related work for mango time-series vision sensing, segmentation, detection, and yield-prediction context
- Caution: not a substitute for orchard-scale per-tree mapping validation

## Irrigation Simulation Sources

### FAO-56 ET/Kc Method

- URL: https://www.fao.org/4/x0490e/x0490e0b.htm
- Best use: authoritative basis for simulation-only `ETc = Kc x ETo` scheduling
- Caution: local ETo, crop stage, canopy cover, irrigation method, soil, and local mango Kc calibration must be treated as assumptions unless field measured

### Mango ET / Kc Studies and Guidance

- Peer-reviewed example: https://www.tandfonline.com/doi/full/10.1080/15538362.2018.1493960
- Industry guidance: https://www.industry.mangoes.net.au/cmsb/media/irrigating-based-on-evapotranspiration_001.pdf
- Best use: realistic context and sensitivity ranges for mango irrigation simulation
- Caution: do not quote exact parameter values unless full text is accessible and the specific value is verified
