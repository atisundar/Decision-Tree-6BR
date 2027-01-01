#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python v10_aggregate.py > v10_final_report.log
python plot_v10_final.py
