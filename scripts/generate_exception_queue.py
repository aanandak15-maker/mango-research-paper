#!/usr/bin/env python3
"""Generate an exception-first inspection queue from Tree Passport GeoJSON."""

from __future__ import annotations

import argparse
import csv
import json
from datetime import date
from pathlib import Path


def median(values: list[float]) -> float:
    ordered = sorted(values)
    n = len(ordered)
    if n == 0:
        return 0.0
    mid = n // 2
    if n % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2.0


def robust_scores(values: list[float]) -> list[float]:
    """Compute MAD-based robust Z-scores (dimensionless).

    Uses the standard formula: (x - median) / (1.4826 * MAD).
    If MAD == 0 (degenerate distribution where >50% of values are identical),
    falls back to (x - median) / max(std_dev, 1.0) to preserve dimensionlessness.
    Scores are clamped to [-10, 10] to prevent extreme outliers from dominating.
    """
    med = median(values)
    deviations = [abs(v - med) for v in values]
    mad = median(deviations)
    if mad == 0.0:
        # Degenerate: more than half the values are exactly at the median.
        # Fall back to standard deviation as scale (still dimensionless).
        import statistics as _stats
        scale = _stats.stdev(values) if len(values) > 1 else 1.0
        scale = scale or 1.0
    else:
        scale = 1.4826 * mad
    return [max(-10.0, min(10.0, (v - med) / scale)) for v in values]


def load_features(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    return payload.get("features", [])


def exception_reason(area_score: float, confidence: float, status: str) -> str:
    reasons = []
    if status != "active":
        reasons.append(f"status_{status}")
    if area_score < -1.5:
        reasons.append("low_canopy_area_proxy")
    if area_score > 1.5:
        reasons.append("high_canopy_area_proxy")
    if confidence < 0.65:
        reasons.append("low_detection_confidence")
    return "|".join(reasons) if reasons else "least_normal_by_rank"


def build_queue(features: list[dict], top_fraction: float) -> list[dict]:
    rows = []
    areas = [float(feature["properties"].get("canopy_area_proxy_px2") or 0) for feature in features]
    area_scores = robust_scores(areas)

    for feature, area_score in zip(features, area_scores):
        props = feature["properties"]
        confidence = float(props.get("confidence") or 0)
        status = str(props.get("status") or "uncertain")
        severity = abs(area_score)
        if status != "active":
            severity += 2.0
        if confidence < 0.65:
            severity += 1.5
        rows.append(
            {
                "tree_id": props.get("tree_id", ""),
                "block_id": props.get("block_id", ""),
                "row_id": props.get("row_id", ""),
                "tree_index": props.get("tree_index", ""),
                "severity_score": round(severity, 4),
                "area_robust_z": round(area_score, 4),
                "exception_reason": exception_reason(area_score, confidence, status),
                "canopy_area_proxy_px2": props.get("canopy_area_proxy_px2", ""),
                "confidence": confidence,
                "recommended_action": "inspect_tree",
                "claim_boundary": "Ranking only; field validation required",
            }
        )

    ranked = sorted(rows, key=lambda row: row["severity_score"], reverse=True)
    keep = max(1, round(len(ranked) * top_fraction)) if ranked else 0
    output = ranked[:keep]
    for index, row in enumerate(output, start=1):
        row["run_date"] = date.today().isoformat()
        row["exception_rank"] = index
        row["exception_percentile"] = round(index / max(len(ranked), 1), 4)
    return output


def write_csv(rows: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = [
        "run_date",
        "tree_id",
        "block_id",
        "row_id",
        "tree_index",
        "exception_rank",
        "exception_percentile",
        "severity_score",
        "area_robust_z",
        "exception_reason",
        "canopy_area_proxy_px2",
        "confidence",
        "recommended_action",
        "claim_boundary",
    ]
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trees", default="data/derived/trees.geojson")
    parser.add_argument("--output", default="data/derived/exceptions_weekly.csv")
    parser.add_argument("--top-fraction", type=float, default=0.05)
    args = parser.parse_args()

    features = load_features(Path(args.trees))
    if not features:
        raise SystemExit("No tree features found. Generate trees.geojson first.")

    rows = build_queue(features, args.top_fraction)
    write_csv(rows, Path(args.output))
    print(f"Wrote {len(rows)} exception rows to {args.output}")


if __name__ == "__main__":
    main()
