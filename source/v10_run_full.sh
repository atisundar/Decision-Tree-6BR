#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sha256sum -c v10_frozen_manifest.sha256 >/dev/null
pids=()
for label in CHAT ACTION WEB MATH CODING UNKNOWN; do
  (flock -n 9 || exit 0; ./v10_benchmark "$label" >> "v10_checkpoints/$label.full.log" 2>&1) 9>"v10_checkpoints/$label.lock" &
  pids+=("$!")
done
status=0
for pid in "${pids[@]}"; do wait "$pid" || status=1;done
date -Is >> v10_checkpoints/runner.log
exit "$status"
