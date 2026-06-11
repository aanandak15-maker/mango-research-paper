#!/usr/bin/env bash
set -euo pipefail

required_files=(
  "README.md"
  "sources/LiteratureMatrix.csv"
  "sources/data_sources.md"
  "notes/Gap_Thesis_Memo.md"
  "notes/Research_Package_Checklist.md"
  "docs/labeling_guidelines.md"
  "schemas/tree_passport_schema.json"
  "schemas/tree_event_schema.json"
  "data/derived/mango_microset_coco.json"
  "data/derived/trees.geojson"
  "data/derived/exceptions_weekly.csv"
  "notebooks/irrigation_simulation.ipynb"
  "paper/tree_passport_manuscript.md"
  "paper/tree_passport_manuscript.docx"
)

for file in "${required_files[@]}"; do
  if [[ ! -f "$file" ]]; then
    echo "Missing required file: $file" >&2
    exit 1
  fi
done

jq empty schemas/tree_passport_schema.json
jq empty schemas/tree_event_schema.json
jq empty data/derived/mango_microset_coco.json
jq empty data/derived/trees.geojson
jq empty notebooks/irrigation_simulation.ipynb

echo "Research package validation passed."
