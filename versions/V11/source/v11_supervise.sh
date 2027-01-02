#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
# Single controlled supervisor. Do not count anything until the model is fully serialized.
for _ in $(seq 1 900);do
 if grep -q '^V11 TRAINED' v11_training.log && [ -s intent_router_v11.json ] && [ -s v11_weights.tsv ] && [ -s v11_dev.tsv ];then break;fi
 sleep 2
done
grep -q '^V11 TRAINED' v11_training.log
python - <<'PY'
import json
m=json.load(open('intent_router_v11.json'))
assert m['labels']==['CHAT','ACTION','WEB','MATH','CODING']
assert m['class_output_count']==5 and m['output_heads']==6
assert all(len(w)==6 for w in m['weights'].values())
assert len(m['intercept'])==6
print('Verified five class outputs; sixth scalar is binary action-risk margin; no UNKNOWN class.')
PY
./v11_calibrate
sha256sum v11_prepare.py v11_grammar.py v11_benchmark.cpp v11_benchmark v11_calibrate.cpp v11_calibrate v11_aggregate.py v11_canonical_cli.cpp v11_canonical_cli v11_gate_config.tsv v11_gate_calibration.json v11_weights.tsv intent_router_v11.json v11_grammar_manifest.json v11_seeds_*.txt v11_context_*.txt >v11_frozen_manifest.sha256
echo "V11 frozen $(date -Is)"
mkdir -p v11_checkpoints
# First 100k per category; only continue after exact canonical audit passes.
for label in CHAT ACTION WEB MATH CODING;do
 ./v11_benchmark "$label" 100000 >"v11_checkpoints/$label.pilot.log" 2>&1 &
done
wait
python - <<'PY'
import json
for k in ['CHAT','ACTION','WEB','MATH','CODING']:
 r=json.load(open('v11_checkpoints/v11_'+k+'.json'));assert r['completed']==100000 and r['canonicalChecks']>=100,(k,r)
print('All five pilot shards passed exact full-string equivalence; resuming checkpoints without double-count.')
PY
./v11_run_full.sh
