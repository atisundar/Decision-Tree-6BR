# Decision Tree 5BR V11 – frozen research release

This version is added to the existing Decision Tree 6BR repository without deleting its earlier V10 files. V11 has **five** classification outputs: CHAT, ACTION, WEB, MATH, CODING. Its sixth scalar is a learned binary ACTION safety margin, not the V10 UNKNOWN class. The name is a project label, not a literal decision-tree estimator. It is a linear SVC intent router, not an answer-producing LLM or action executor.

## Frozen cloud evaluation

| Measurement | Verified result |
|---|---:|
| Training examples | 276,095 |
| Features | 48,683 |
| Scalar coefficients | 292,104 |
| Serialized JSON | 7,489,321 bytes |
| Distinct normalized synthetic strings | 15,000,000,000 |
| Duplicate normalized strings | 0 by injective construction |
| Distinct base forms | 40,926 |
| Exact full-text canonical audits | 1,501,485 |
| Raw accuracy | 96.68552432% (14,502,828,648 correct) |
| Guarded accuracy | 94.07748784% (14,111,623,176 correct) |
| Guarded ACTION precision | 99.458345407% |
| Guarded ACTION recall | 72.811331933% |
| Guarded false ACTION classifications | 11,896,013 |

![V11 benchmark](Decision_Tree_5BR_V11_Cloud_Benchmark.png)

The run evaluated 3 billion strings per class, balanced across English, Hindi and Hinglish. Each string was evaluated using its own feature composition; 1,501,485 full-string audits matched canonical computation. Although strings are unique, **many are semantically correlated neutral-context combinations**, not independent semantic concepts, real-user utterances or phone executions. The five-class V11 distribution differs from six-class V10, so aggregate numbers are not a fair head-to-head comparison. No actual action was executed. False ACTION classifications remain substantial, despite high precision. Do not connect the classifier directly to unrestricted phone commands. Independent permission, ambiguity, intent and native-action validation remain necessary. The benchmark does not establish production safety or general real-world accuracy.

- [Exact evaluation JSON](evaluation_v11.json)
- [Browsable source](source/)
- [Public frozen archive manifest](archive/manifest.json)
- Historical V10: [repository root](../../README.md) and [V10 reproducibility](../../source/V10_REPRODUCIBILITY.md).

## Restore and verify the release

From a repository checkout, run:

```sh
python3 versions/V11/archive/restore.py
mkdir v11-work
unzip versions/V11/archive/v11-public.zip -d v11-work
cd v11-work
sha256sum -c PUBLIC_SHA256SUMS
```

The archive contains exact frozen V11 model JSON and TSV, sources, gate configuration and calibration, grammar seeds and contexts, original frozen hash manifest, final aggregate JSON, graph and five summary checkpoints. The original frozen manifest also identifies three original compiled executables (not distributed). Rebuild those from source on Linux with C++17:

```sh
g++ -O3 -std=c++17 v11_benchmark.cpp -o v11_benchmark
g++ -O3 -std=c++17 v11_calibrate.cpp -o v11_calibrate
g++ -O3 -std=c++17 v11_canonical_cli.cpp -o v11_canonical_cli
printf 'open calculator\nwhat is a calculator\n17 times 24\n' | ./v11_canonical_cli
```

CLI expects normalized inputs; it prints raw and guarded labels rather than answers or actions. The frozen gate is used without recalibration. For a small independent smoke benchmark, run:

```sh
./v11_benchmark CHAT 10000
```

The archive includes only final aggregate JSON checkpoints, no state files. A new benchmark starts at zero; resume states are produced by the evaluator itself. Full evaluation is resource intensive. To reproduce the full run using rebuilt binaries, first verify PUBLIC_SHA256SUMS as above; preserve the original manifest, then write a local runtime manifest containing rebuilt executable hashes. Do not treat a rebuilt binary hash as the original one.

```sh
cp v11_frozen_manifest.sha256 v11_original_frozen_manifest.sha256
grep -vE '  v11_(benchmark|calibrate|canonical_cli)$' v11_original_frozen_manifest.sha256 > v11_frozen_manifest.sha256
sha256sum v11_benchmark v11_calibrate v11_canonical_cli >> v11_frozen_manifest.sha256
python3 -m pip install numpy matplotlib
bash v11_run_full.sh
```

Compare category matrices and counts to the frozen report; compute time and graph rendering may differ. The original supervisor is documented for provenance and expects private developer training files/logs; it is not required to replay the frozen benchmark.

For training, `v11_prepare.py` depends on `v10_prepare.py`, `training_examples_v10.json`, V10 seeds, V10 calibration and V10 challenge data from the preserved V10 public archive. Copy those files into the working directory after restoring V10. Training uses NumPy, SciPy and scikit-learn; library versions/float serialization may affect exact bytes. Regenerating V11 grammar from scratch also requires the original historical training/seed/calibration corpus, some of which is not in this public release. Use the supplied frozen V11 seeds and contexts for exact evaluation, rather than claiming a full from-scratch corpus regeneration.

Public release deliberately omits compiled binaries, large training/development dumps that can be derived from archived V10 inputs, large run logs/sample dumps, and all private Android reference prompts, app source, phone records, credentials and third-party specialist weights. No user-specific material is required to evaluate this standalone router.
