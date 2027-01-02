#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c v11_frozen_manifest.sha256 >/dev/null
mkdir -p v11_checkpoints
pids=()
for label in CHAT ACTION WEB MATH CODING; do
 (flock -n 9 || exit 1; ./v11_benchmark "$label" >> "v11_checkpoints/$label.full.log" 2>&1) 9>"v11_checkpoints/$label.lock" &
 pids+=("$!")
done
status=0
for pid in "${pids[@]}";do wait "$pid"||status=1;done
date -Is >> v11_checkpoints/runner.log
[ "$status" -eq 0 ] || exit "$status"
python v11_aggregate.py >v11_final_report.log 2>&1
