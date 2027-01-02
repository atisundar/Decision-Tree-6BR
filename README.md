# Decision Tree 5BR V11 | historical 6BR V10

**Atisundar Singh | Versioned research: V11 and historical V10** — the existing repository URL is retained.

## Latest version: V11

[Decision Tree 5BR V11](versions/V11/README.md) introduces five class outputs and an independent binary ACTION-risk head. Its 15-billion-string synthetic benchmark measured 96.68552432% raw and 94.07748784% guarded accuracy. It is not a real-world safety validation. V10 below remains preserved as the historical six-class research version.

## Historical V10 architecture

V10 was an experimental multilingual intent router for **CHAT, ACTION, WEB, MATH, CODING and UNKNOWN**. It selects a specialist route rather than producing answers or executing phone actions; UNKNOWN is a rejection outcome. Intended for Hindi, English and Hinglish assistant workflows.

The historical V10 name describes six routing outcomes. The final estimator is not a literal decision-tree algorithm or billion-parameter language model: it uses a linear SVC over binary word/bigram and Unicode character features, a separate binary ACTION safety head, and calibrated capability/negation/quotation checks.

## Historical final cloud benchmark (V10)

- 203,877 training examples; 44,059 features; 308,420 scalar coefficients; 7,737,626-byte exported JSON.
- 18,000,000,000 unique normalized synthetic strings individually evaluated: 3 billion per outcome. **These are not independent semantic ideas**: 126,069 novel base strings with many correlated neutral context combinations.
- Raw accuracy: **94.93993437%** (17,089,188,186 correct).
- Guarded accuracy: **89.96640580%** (16,193,953,044 correct).
- Guarded ACTION precision **99.85218446%**, recall **59.93144657%**, **2,661,574 false ACTION routes** (simulation only, no actual action execution).
- Separate 180 manually authored natural-style prompts: guarded 156/180, two false ACTION. Not human recordings.
- Exact full-text canonical audits: 1,801,782. An earlier aborted implementation attempt is preserved for provenance and excluded from final counts.
- The 99.9% target was **not achieved**. The final guard substantially reduces false-action routes but rejects many valid actions. General real-user accuracy and unrestricted action safety are not established.

![V10 final synthetic benchmark](reports/Decision_Tree_6BR_V10_Final_Cloud_Benchmark.png)

For complete methodology, caveats, same-set comparison and instructions see [V10 reproducibility](source/V10_REPRODUCIBILITY.md). Historical reports/graphs retain their original version-specific test distributions; cross-version scores are not necessarily comparable.

## Repository guide

- [source/](source/): browsable final V10 classifier, evaluation and generator source.
- [reports/](reports/): exact aggregate reports, selected early development examples and graphs.
- [archive/](archive/): split exact V10 reproducibility ZIP with frozen model, training data, independent synthetic grammar, checkpoints and manifests. Reconstruct with `python archive/restore.py`, then extract the resulting ZIP. SHA-256 checks both parts and complete archive.
- Quick verification: extracted archive instructions support canonical CLI inference and full cloud benchmark; the complete 18B run is resource intensive. The browsable source tree alone does not contain all frozen dependency files.

No private phone records, screenshots, Android app source, credentials or third-party specialist weights are included. This repository is the standalone router research project, not the SIC app.

## Controlled Android integration checks

The final SIC app integrated the V10 router with an independent restrictive action/capability overlay. On a Galaxy F55, the controlled diagnostic repeated 45 historical fixtures 40 times (1,800 comparisons), with zero raw/guarded/overlay reference mismatches; mean already-loaded classification time was about 1.064 ms. These are repeated historical diagnostic inputs, not 1,800 independent accuracy samples, not cold-load latency, and not part of the 18B synthetic total. 52 app tests passed. Controlled production Gemma3 CHAT and Qwen CODING smoke checks passed, with model release confirmed. A coding smoke input that V10 raw routed to ACTION and guarded to UNKNOWN was recovered by the separate explicit coding validator, demonstrating the need for that overlay. No phone actions or network calls were executed during these checks. These observations do not validate every specialist, unrestricted execution or general real-world safety. These checks concern the historical V10 version only; see the separately versioned V11 research above.
