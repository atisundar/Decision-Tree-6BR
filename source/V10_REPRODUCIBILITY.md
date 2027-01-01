# Decision Tree 6BR V10 FINAL (formerly Decision Tree 5BR)

18 billion unique normalized synthetic routing strings evaluated, 3 billion per each six outcomes: CHAT, ACTION, WEB, MATH, CODING, UNKNOWN. Raw 94.93993437%; guarded 89.96640580%. 99.9% target NOT met. This is experimental research, not a claim of real-user accuracy, real phone action safety or readiness for deployment.

## Exact V10 results
- 203,877 training examples, 44,059 features, 308,420 scalar coefficients (seven outputs: six class scores plus independent binary ACTION safety score). Weights JSON 7,737,626 bytes. Despite the project name, the selected estimator is a linear support-vector classifier, not a literal tree ensemble, and not a billion-parameter neural LLM.
- 17,089,188,186 / 18,000,000,000 raw correct; 16,193,953,044 / 18,000,000,000 guarded correct.
- Guarded Action precision 99.85218446%, recall 59.93144657%, 2,661,574 false ACTION routes (simulated only; zero actual phone actions).
- Separate 180 manually authored natural-style challenge: raw 157/180; guarded 156/180; false ACTION 2. No challenge prompts counted in 18B.
- Same-set comparison 18,000 identical V10 full-text inputs: V9 raw 87.3556%, guarded 84.3111%; V10 raw 94.9944%, guarded 89.9722%. Action false positives 38 → 3. Cross-version headline scores are different test distributions.
- Exact canonical full-rendered text audits: 1,801,782; compare all seven score values, normalized cue vectors, raw/guarded outcomes. All final-run audited checks matched.

## Prior-development selection
V9 and earlier material became V10 development data. The held-out calibration subset (19,538 incl 90 prior natural-style prompts) was excluded from fitting. Candidate comparison: binary word/bigram LinearSVC, richer Unicode char 3/4gram SVC, alternative SGD modified-Huber. Selected richer SVC because stronger prior natural challenge accuracy and combined objective; separate hard-negative binary action head fitted with action-like negatives upweighted. Prior-dev guard calibration tested 216 combinations of raw margin, independent head, recovery and explicit non-action repair. Initial selected guard had zero false ACTION on prior dev with 87.3823% Action recall and 95.5556% natural-style guard accuracy. Expanded action grammar candidate offered 88.5876% synthetic recall but only 88.8889% natural accuracy; selected initial because quality and representative natural-style coverage mattered more than headline synthetic recall. Both had zero observed prior-development false ACTION; this does not imply perfect future precision. Model, gate thresholds, grammar and 180 independent tests frozen before V10 outcomes.

## Unique strings, exact evaluation, and audit correction
126,069 globally unique normalized base strings (Hindi / English / Hinglish), exact-disjoint from prior training/calibration/base records. Main synthetic context pools are three fields with 200 unique options each, same pools for every class in the language, no label/ID tokens. New reserved separators absent previous records/grammars. Deterministic mixed-radix index uniquely constructs each normalized string. **Not 18B independent semantic ideas**; many highly correlated variations of base templates, no human speech or actions.

For each tuple, compute exact union of base/context binary features plus cross-boundary bigrams: add independent sums, subtract duplicates, include unseen boundary, compute seven scores and guard cues. No multiplication of a single prediction by context count. Audit full rendered strings independently. In the first partial implementation attempt, a strict audit caught a conditional RECIPIENT cue-vector composition mismatch despite all seven numerical scores and both predictions matching. It was a computation equivalence issue, not an accuracy issue. The canonical logic was preserved by postponing the conditional recipient flag until after union; original manifest/source and aborted 256,200,000 checkpointed counts archived, all those rows excluded from final totals. Final corrected run starts from zero and freezes new equivalent computation manifest; weights, gate thresholds and test grammar unchanged. A longer 20M-per-class preflight passed all score/cue checks, then six supervised workers resumed full target. Atomic checkpoints and per-class locks preserve exact counts on interruption.

## Reproduce
Python 3, NumPy, scikit-learn 1.8.0, Matplotlib, C++17, GNU sha256sum/flock.
1. OPENBLAS_NUM_THREADS=3 python v10_prepare.py. For exact frozen weights, use the supplied exported artifacts rather than refitting across platforms.
2. g++ -O3 -std=c++17 -o v10_benchmark v10_benchmark.cpp. Supplied gate config, selection note, source, grammar and manifest are frozen. The dev-only alternative configs and calibration programs are included.
3. sha256sum -c v10_frozen_manifest.sha256, then bash v10_run_full.sh (fresh directory without original checkpoint records for a fresh run; otherwise interrupted workers resume).
4. g++ -O3 -std=c++17 -o v10_canonical_cli v10_canonical_cli.cpp; python v10_eval_challenge.py. Compile previous V9 canonical CLI with previous frozen model/config and then python compare_v9_v10_same_holdout.py.
5. When all six counters are exactly 3,000,000,000: bash v10_finalize.sh, then python v10_package.py.

Contains no personal phone records, credentials or external specialist-model weights. A real app still requires independent human user speech testing, Android implementation parity, supported capability validation and execution safety, memory/latency/battery testing. No V11 is included.
