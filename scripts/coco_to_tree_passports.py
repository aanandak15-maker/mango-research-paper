#!/usr/bin/env python3
"""Convert COCO mango-tree annotations into Tree Passport GeoJSON."""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def bbox_center(bbox: list[float]) -> tuple[float, float]:
    x, y, w, h = bbox
    return x + w / 2.0, y + h / 2.0


def assign_rows(points: list[dict], row_threshold_px: float) -> list[dict]:
    if not points:
        return []

    sorted_points = sorted(points, key=lambda item: item["cy"])
    rows: list[list[dict]] = []

    for point in sorted_points:
        placed = False
        for row in rows:
            mean_y = sum(item["cy"] for item in row) / len(row)
            if abs(point["cy"] - mean_y) <= row_threshold_px:
                row.append(point)
                placed = True
                break
        if not placed:
            rows.append([point])

    output: list[dict] = []
    for row_number, row in enumerate(rows, start=1):
        row_id = f"R{row_number:03d}"
        for tree_index, point in enumerate(sorted(row, key=lambda item: item["cx"]), start=1):
            point["row_id"] = row_id
            point["tree_index"] = tree_index
            output.append(point)

    return output


def build_features(coco: dict, block_id: str, row_threshold_px: float) -> list[dict]:
    """
    Convert COCO annotations to Tree Passport GeoJSON features.

    IMPORTANT: Row clustering is applied PER IMAGE because each image has its
    own independent pixel coordinate frame. Pooling centroids across images
    would mix incompatible coordinate systems.

    Each image receives a unique block sub-ID (e.g., BLK01-IMG001) so that
    tree IDs are globally unique across the microset. The format is:
        {BLOCK_ID}-IMG{img_seq:03d}-{ROW_ID}-{TREE_INDEX}
    e.g.: BLK01-IMG001-R002-T0003
    """
    images = {image["id"]: image for image in coco.get("images", [])}
    annotations_by_image: dict[int, list[dict]] = defaultdict(list)

    for annotation in coco.get("annotations", []):
        if "bbox" not in annotation:
            continue
        annotations_by_image[annotation["image_id"]].append(annotation)

    features: list[dict] = []
    now = datetime.now(timezone.utc).isoformat()

    for img_seq, (image_id, annotations) in enumerate(
        sorted(annotations_by_image.items(), key=lambda pair: str(pair[0])), start=1
    ):
        image = images.get(image_id, {})
        image_name = image.get("file_name", f"image_{image_id}")
        points = []

        for annotation in annotations:
            x, y, w, h = [float(value) for value in annotation["bbox"]]
            cx, cy = bbox_center([x, y, w, h])
            points.append(
                {
                    "annotation_id": annotation.get("id"),
                    "image_id": str(image_id),
                    "image_name": image_name,
                    "bbox": [x, y, w, h],
                    "cx": cx,
                    "cy": cy,
                    "area_proxy_px2": float(annotation.get("area", w * h)),
                    "confidence": float(annotation.get("score", 1.0)),
                }
            )

        img_block_id = f"{block_id}-IMG{img_seq:03d}"
        for point in assign_rows(points, row_threshold_px):
            tree_id = f"{img_block_id}-{point['row_id']}-T{point['tree_index']:04d}"
            features.append(
                {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [round(point["cx"], 3), round(point["cy"], 3)],
                    },
                    "properties": {
                        "tree_id": tree_id,
                        "block_id": block_id,
                        "img_block_id": img_block_id,
                        "image_sequence": img_seq,
                        "row_id": point["row_id"],
                        "tree_index": point["tree_index"],
                        "source_image_id": point["image_name"],
                        "source_annotation_id": point["annotation_id"],
                        "method": "manual_label",
                        "confidence": point["confidence"],
                        "bbox_xywh": point["bbox"],
                        "canopy_area_proxy_px2": round(point["area_proxy_px2"], 3),
                        "status": "active",
                        "created_at": now,
                        "updated_at": now,
                    },
                }
            )

    return features


def write_geojson(features: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "type": "FeatureCollection",
        "name": "mango_tree_passports",
        "crs": {"type": "name", "properties": {"name": "image_pixel"}},
        "features": features,
    }
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)
        handle.write("\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--coco", default="data/derived/mango_microset_coco.json")
    parser.add_argument("--output", default="data/derived/trees.geojson")
    parser.add_argument("--block-id", default="BLK01")
    parser.add_argument("--row-threshold-px", type=float, default=45.0)
    args = parser.parse_args()

    coco = load_json(Path(args.coco))
    features = build_features(coco, args.block_id, args.row_threshold_px)

    if not features:
        raise SystemExit(
            "No COCO annotations with bbox found. Label images in CVAT and export COCO before generating real tree passports."
        )

    write_geojson(features, Path(args.output))
    print(f"Wrote {len(features)} tree passport features to {args.output}")


if __name__ == "__main__":
    main()
