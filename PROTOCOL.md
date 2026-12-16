# Whole-pipeline pushdown review: prospective protocol

Question: do the released pandas baseline and pushed pipeline expressions preserve the same output row multiset under a bounded native execution, and can specific integration repairs identified during source reading restore agreement?

This is a local executable integration study after *Optimal Predicate Pushdown Synthesis*. It does not rerun Pusharoo synthesis, replace its bisimulation proof, or reproduce the source's 100-million-row timing benchmark. No theorem defect is presumed.

## Frozen census and environment

Use all 27 pandas benchmark scripts at upstream commit c49d5f0ac8aac2beeccecba47876efb541c2030f. Cross each with row counts 2,000, 8,000 and 32,000 and generator seeds 42, 20261216 and 20261217: exactly 243 executions. No case is selected based on output. The upstream generator, distributions, mapping code, original pipeline, predicates and pushed pipeline are retained. An AST adapter chooses the fresh-generation branch, replaces only the generate call's rows/seed keywords, removes the Parquet write, and extracts timed pipeline bodies. No original source file is edited. Version pins: Python3.11, pandas2.3.3, NumPy2.0.2. No Spark, Docker, OCaml solver build or GPU work is performed.

Primary endpoint: per-benchmark number of runs where the original and released pushed pipelines both execute and return identical columns and value row multisets. Record errors separately. Equality ignores row order, index and dtype representation, but preserves duplicate multiplicity and column names. Finite numeric integer/float values compare as exact rational values (binary float numerator/denominator); booleans stay distinct from numbers, missing values compare as null. Save original and candidate output counts/hashes plus missing/extra row counts and up to three witness rows. Both-empty agreement is separately identifiable from saved counts and must not be counted as nonvacuous evidence.

## Separate integration-repair arm

Static source reading motivates three bounded repairs, fixed before measurement:

1. In the four 20Nov scripts, change only the optimized join-back receiver from df_pre to the original df. The accepted aggregate keys should select original payload rows, including rows omitted from the aggregation input.
2. In the three Chicago and four Flaredown scripts, complete the optimized indicator-aggregation result using all original group keys, filling missing Boolean aggregate fields with False, before the residual is applied. Preserve output column order. This restores groups whose only rows were filtered and whose default indicator tuple may satisfy a negated postcondition.
3. In Ada1_4, remove the extra intermediate out_pre subscript assignment in the pushed pipeline that is not in the original target predicate. Leave its intended residual expression unchanged.

All other benchmark ASTs remain unchanged in this arm. These are source-integration repairs, not synthesized stronger predicates or new Pusharoo proofs. Compare this arm with the same baseline and report any remaining mismatch or exception. Do not add repairs after inspecting outcomes; any later change requires a separate explicitly amended study.

## Recording and limits

Execute serially, baseline then released then repaired within each dataset. Preserve any runtime exception as an outcome and continue the frozen census. Stop after 3,600 seconds total. Never overwrite or silently resume an existing first-results directory. Print only completion counts until terminal; inspect scientific outcomes afterwards. Check frozen hashes and pinned upstream commit before first execution. Save the first outputs unchanged and independently validate the measurement records before publishing.

Timing is recorded once per arm only as descriptive execution evidence. Concurrent molecular work makes these unsuitable for stable performance claims; no speedup hypothesis or timing confidence interval is registered. The primary assessment concerns correctness on this synthetic finite grid, not arbitrary data, source-scale performance or clinical/financial deployment. Public source files have no root license visible; do not redistribute the artifact code. Publish own adapter, source hashes and retrieval instructions with attribution, preserving upstream access links.
