#!/usr/bin/env bash
set -euo pipefail

repo_api="https://api.github.com/repos/lbirla/Mango_tree_satellite_data/contents"
out_dir="data/raw/mango_satellite_sample"
manifest="data/raw/mango_satellite_sample_manifest.csv"
limit="${1:-50}"

mkdir -p "$out_dir"

tmp_json="$(mktemp)"
curl -fsSL "$repo_api" -o "$tmp_json"

{
  echo "image_id,file_name,local_path,source_url,license_status,notes"
  jq -r --argjson limit "$limit" '
    [.[] | select(.type == "file" and (.name | test("\\.jpg$"; "i")))] |
    sort_by(.name) |
    .[:$limit][] |
    [.name, .name, ("data/raw/mango_satellite_sample/" + .name), .download_url, "no_declared_repository_license", "Local feasibility use only; do not redistribute without permission"] |
    @csv
  ' "$tmp_json"
} > "$manifest"

jq -r --argjson limit "$limit" '
  [.[] | select(.type == "file" and (.name | test("\\.jpg$"; "i")))] |
  sort_by(.name) |
  .[:$limit][] |
  [.name, .download_url] |
  @tsv
' "$tmp_json" | while IFS=$'\t' read -r name url; do
  if [[ ! -f "$out_dir/$name" ]]; then
    curl -fsSL "$url" -o "$out_dir/$name"
  fi
done

rm -f "$tmp_json"

echo "Downloaded/verified $limit image entries in $out_dir"
echo "Manifest written to $manifest"
