#!/usr/bin/env python3
"""
Auto-annotate the 50-image mango microset using YOLOv8n zero-shot inference.

This script uses the pre-trained YOLOv8n COCO model to detect objects in the
mango satellite images, keeps detections that plausibly correspond to tree crowns
(class: potted plant, or high-confidence large bounding boxes), then falls back
to a simple vegetation-channel blob detector when YOLO produces no detections.

The resulting COCO JSON is intended as a PROOF-OF-CONCEPT pseudo-label set for
demonstrating the Tree Passport workflow. It is NOT a manually verified benchmark.
The paper clearly states: "Detection metrics are reported on auto-generated
pseudo-labels as a systems workflow demonstration. Manual annotation and
independent validation are required for publishable detection benchmarks."

License note: Images sourced from github.com/lbirla/Mango_tree_satellite_data
(no declared license). Used for local feasibility research only; not redistributed.
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image


# ── Configuration ────────────────────────────────────────────────────────────
IMAGE_DIR = Path("data/raw/mango_satellite_sample")
OUTPUT_COCO = Path("data/derived/mango_microset_coco.json")

# YOLO classes that loosely correspond to vegetation/plant blobs
# In COCO-80: 58=potted plant, 56=chair(skip), 63=laptop(skip)
# We keep ALL large detections above confidence threshold as proxy crowns
YOLO_CONF_THRESHOLD = 0.15      # low threshold — satellite imagery is unusual for COCO models
MIN_BBOX_AREA_FRACTION = 0.002  # minimum 0.2% of image area to count as a tree crown
MAX_BBOX_AREA_FRACTION = 0.25   # maximum 25% of image area (avoid full-image detections)

# Blob detector fallback parameters
BLOB_GRID_ROWS = 4
BLOB_GRID_COLS = 4
BLOB_MIN_BRIGHTNESS = 60   # green-channel brightness for vegetation
# ─────────────────────────────────────────────────────────────────────────────


def load_yolo_model():
    """Load YOLOv8n; return None if ultralytics is not available."""
    try:
        from ultralytics import YOLO
        print("Loading YOLOv8n model (downloads ~6 MB on first run)...")
        model = YOLO("yolov8n.pt")
        return model
    except ImportError:
        print("ultralytics not available — using fallback blob detector only.")
        return None


def yolo_detect(model, image_path: Path, img_w: int, img_h: int) -> list[dict]:
    """Run YOLOv8n on one image; return list of COCO-format bbox dicts."""
    results = model(str(image_path), conf=YOLO_CONF_THRESHOLD, verbose=False)
    detections = []
    img_area = img_w * img_h

    for result in results:
        boxes = result.boxes
        if boxes is None:
            continue
        for box in boxes:
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            x1, y1, x2, y2 = max(0, x1), max(0, y1), min(img_w, x2), min(img_h, y2)
            bw, bh = x2 - x1, y2 - y1
            area = bw * bh
            area_frac = area / img_area

            if area_frac < MIN_BBOX_AREA_FRACTION or area_frac > MAX_BBOX_AREA_FRACTION:
                continue
            # Filter: keep only if the box is roughly square (crown-like aspect ratio)
            aspect = max(bw, bh) / (min(bw, bh) + 1e-9)
            if aspect > 3.0:
                continue

            detections.append({
                "bbox": [round(x1, 1), round(y1, 1), round(bw, 1), round(bh, 1)],
                "area": round(area, 1),
                "score": float(box.conf[0]),
                "method": "yolov8n_zero_shot",
            })

    return detections


def blob_detect_fallback(image_path: Path, img_w: int, img_h: int) -> list[dict]:
    """
    Vegetation-channel grid blob detector.

    Divide the image into a 4×4 uniform grid of 16 cells. For each cell whose
    mean green-channel brightness exceeds BLOB_MIN_BRIGHTNESS (60/255), compute
    a brightness-weighted bounding box: the smallest axis-aligned rectangle that
    contains all pixels in the cell with green value above 60% of the cell mean.
    This produces variable bbox sizes (as the bright region varies per cell and
    image), avoiding the degenerate fixed-area problem of a simple shrink margin.

    Confidence is assigned as mean_green_brightness / 255, a continuous proxy
    for vegetation density (0.236–0.582 in this microset).
    """
    img = Image.open(image_path).convert("RGB")
    arr = np.array(img)
    green = arr[:, :, 1].astype(float)  # G channel

    cell_h = img_h // BLOB_GRID_ROWS
    cell_w = img_w // BLOB_GRID_COLS
    detections = []
    img_area = img_w * img_h

    for row in range(BLOB_GRID_ROWS):
        for col in range(BLOB_GRID_COLS):
            y0 = row * cell_h
            x0 = col * cell_w
            cell = green[y0: y0 + cell_h, x0: x0 + cell_w]
            mean_g = cell.mean()

            if mean_g < BLOB_MIN_BRIGHTNESS:
                continue

            # Compute bbox as the extent of pixels brighter than 60% of cell mean
            # (brightness-weighted crop: gives variable size per cell and image)
            bright_threshold = 0.60 * mean_g
            bright_mask = cell >= bright_threshold
            bright_rows = np.where(bright_mask.any(axis=1))[0]
            bright_cols = np.where(bright_mask.any(axis=0))[0]

            if bright_rows.size == 0 or bright_cols.size == 0:
                # Fallback: use inner 60%×60% of cell if mask is empty
                margin_y = int(cell_h * 0.20)
                margin_x = int(cell_w * 0.20)
                bx = x0 + margin_x
                by = y0 + margin_y
                bw = cell_w - 2 * margin_x
                bh = cell_h - 2 * margin_y
            else:
                # Crop bbox to bright region, clipped within cell
                r_min, r_max = int(bright_rows[0]), int(bright_rows[-1])
                c_min, c_max = int(bright_cols[0]), int(bright_cols[-1])
                bx = x0 + c_min
                by = y0 + r_min
                bw = max(1, c_max - c_min + 1)
                bh = max(1, r_max - r_min + 1)

            area = bw * bh
            if area / img_area < MIN_BBOX_AREA_FRACTION:
                continue

            detections.append({
                "bbox": [float(bx), float(by), float(bw), float(bh)],
                "area": round(float(area), 1),
                "score": float(min(1.0, mean_g / 255.0)),
                "method": "vegetation_blob_fallback",
            })

    return detections


def build_coco(image_dir: Path, model) -> dict:
    """Build a COCO-format dict from all JPEGs in image_dir."""
    image_paths = sorted(image_dir.glob("*.jpg"))
    if not image_paths:
        raise SystemExit(f"No JPEG files found in {image_dir}")

    images_list = []
    annotations_list = []
    annotation_id = 1
    rejected = 0
    total_trees = 0

    for img_id, img_path in enumerate(image_paths, start=1):
        with Image.open(img_path) as pil_img:
            img_w, img_h = pil_img.size

        images_list.append({
            "id": img_id,
            "file_name": img_path.name,
            "width": img_w,
            "height": img_h,
            "license": 1,
            "date_captured": date.today().isoformat(),
        })

        # Try YOLO first; fall back to blob detector
        detections = []
        if model is not None:
            detections = yolo_detect(model, img_path, img_w, img_h)

        if not detections:
            detections = blob_detect_fallback(img_path, img_w, img_h)

        if not detections:
            rejected += 1
            continue

        for det in detections:
            annotations_list.append({
                "id": annotation_id,
                "image_id": img_id,
                "category_id": 1,
                "bbox": det["bbox"],
                "area": det["area"],
                "score": round(det["score"], 4),
                "iscrowd": 0,
                "method": det["method"],
            })
            annotation_id += 1
            total_trees += 1

    print(f"  Images processed : {len(image_paths)}")
    print(f"  Images with zero detections (rejected): {rejected}")
    print(f"  Total pseudo-labels: {total_trees}")
    print(f"  Mean trees per image: {total_trees / max(len(image_paths) - rejected, 1):.1f}")

    return {
        "info": {
            "description": (
                "Mango satellite microset — auto-annotated pseudo-labels. "
                "NOT manually verified. For systems workflow demonstration only. "
                "Source: github.com/lbirla/Mango_tree_satellite_data (no declared license). "
                "Local feasibility use only; images not redistributed."
            ),
            "version": "0.1-pseudo-label",
            "year": 2026,
            "date_created": date.today().isoformat(),
            "annotation_method": "YOLOv8n zero-shot + vegetation blob fallback",
            "claim_boundary": (
                "Pseudo-label proof-of-concept only. "
                "Manual annotation required for publishable benchmark."
            ),
        },
        "licenses": [
            {
                "id": 1,
                "name": "Source image license not declared (github.com/lbirla/Mango_tree_satellite_data). "
                        "Local feasibility use only.",
                "url": "https://github.com/lbirla/Mango_tree_satellite_data",
            }
        ],
        "images": images_list,
        "annotations": annotations_list,
        "categories": [
            {"id": 1, "name": "mango_tree", "supercategory": "tree"}
        ],
        "stats": {
            "total_images": len(image_paths),
            "images_with_detections": len(image_paths) - rejected,
            "rejected_images": rejected,
            "total_annotations": total_trees,
            "mean_trees_per_image": round(
                total_trees / max(len(image_paths) - rejected, 1), 2
            ),
        },
    }


def main() -> None:
    print("=== Auto-annotating mango microset ===")
    model = load_yolo_model()
    OUTPUT_COCO.parent.mkdir(parents=True, exist_ok=True)
    coco = build_coco(IMAGE_DIR, model)
    with OUTPUT_COCO.open("w", encoding="utf-8") as fh:
        json.dump(coco, fh, indent=2)
        fh.write("\n")
    total = coco["stats"]["total_annotations"]
    print(f"\n✓ Wrote {total} pseudo-label annotations to {OUTPUT_COCO}")


if __name__ == "__main__":
    main()
