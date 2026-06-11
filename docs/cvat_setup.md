# CVAT Setup for Mango Microset

Use this after running:

```bash
bash scripts/download_mango_sample.sh 50
```

## Project

- Project name: `mango_tree_passport_microset_v0_1`
- Label: `mango_tree`
- Shape type: rectangle for Sprint 1
- Optional shape type: polygon only if individual canopy boundaries are visually reliable

## Upload

Upload images from:

```text
data/raw/mango_satellite_sample/
```

Keep the manifest:

```text
data/raw/mango_satellite_sample_manifest.csv
```

## Export

Export annotations from CVAT as COCO 1.0 and place the JSON at:

```text
data/derived/mango_microset_coco.json
```

## Review Rule

Reject or mark ambiguous images rather than forcing labels. The paper should report how many images were rejected and why.

## License Note

The current sample source has no declared repository license. Use it for local feasibility work only unless permission is obtained.
