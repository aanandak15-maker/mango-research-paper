# Research Package Checklist

## Claim Discipline

- [ ] Do not claim yield increase.
- [ ] Do not claim real-world water savings.
- [ ] Do not claim disease, pest, labor, or revenue impact.
- [ ] Label irrigation outputs as simulation only.
- [ ] Separate validated model outputs from proposed operational architecture.

## Minimum Artifacts for a Credible Preprint

- [x] `LiteratureMatrix.csv`
- [x] `Gap_Thesis_Memo.md`
- [x] `data_sources.md` with licenses and download instructions
- [x] `labeling_guidelines.md`
- [x] `mango_microset_coco.json`
- [x] `tree_passport_schema.json`
- [x] `tree_event_schema.json`
- [x] `trees.geojson`
- [x] `exceptions_weekly.csv`
- [x] `irrigation_simulation.ipynb`
- [x] `README.md` with one-command reproduction steps

## Suggested Search Strings for Continued Work

- `"mango tree segmentation UAV crown detection"`
- `"mango tree counting satellite imagery YOLOv8"`
- `"mango orchard crop coefficient evapotranspiration Kc"`
- `"orchard localization tree detection open source dataset"`
- `"individual tree crown detection remote sensing benchmark dataset"`
- `"FAO-56 crop coefficient single Kc ETc ETo"`

## First Implementation Sprint

1. Download or inspect mango satellite sample data. `[script added: scripts/download_mango_sample.sh]`
2. Build a 50-image label set.
3. Export COCO labels from CVAT.
4. Write schema files. `[done]`
5. Generate tree IDs from centroids with row fitting. `[script added: scripts/coco_to_tree_passports.py]`
6. Produce an exception queue from simple features. `[script added: scripts/generate_exception_queue.py]`
7. Run a small ET/Kc simulation with sensitivity ranges. `[notebook scaffold added]`
