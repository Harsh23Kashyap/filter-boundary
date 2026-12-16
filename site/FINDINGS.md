# Whole-pipeline pushdown review

## Actual result

The pinned artifact's 27 pandas pipelines were executed on three scaled input sizes and three seeds, producing 243 comparisons. All original and candidate pipeline bodies executed successfully. The released pushed pipelines matched the baseline's columns and output row multiset in 176 comparisons and differed in 67. A separately frozen integration-repair arm matched in 221 and differed in 22. It fixed 59 comparisons and introduced 14 regressions. It is therefore a partial, unsafe-to-generalize repair, not a deployable universal optimizer.

Eighteen comparisons in each arm had empty baseline and candidate outputs. Those are vacuous agreements and are separated from nonempty-output evidence. The baseline itself is a released executable pipeline, not an independently established intended query specification.

## What was run

The code is pinned at utopia-group/pushdown commit c49d5f0ac8aac2beeccecba47876efb541c2030f. Every pandas benchmark is included: 27 programs across seven UDF families. Inputs use the released generator at 2,000, 8,000 and 32,000 rows with seeds 42, 20261216 and 20261217. The adapter changes the generation size/seed, uses the fresh-data branch, suppresses Parquet writes and extracts pipeline expressions. It preserves the baseline and released pushed expressions.

The primary endpoint compares output columns and typed row multisets, ignoring order/index/dtype representation but preserving duplicate multiplicity. Finite numeric values compare by exact rational value; missing values normalize to null and booleans remain distinct from numbers. Output counts, hashes and up to three missing/extra row examples are saved. Python 3.11.14, pandas 2.3.3 and NumPy 2.0.2 were used.

An independent re-execution used textual source extraction instead of the collector's AST extraction, an independently implemented group completion, and separate typed multiset arithmetic. It checked all 243 datasets and agreed on execution states, row counts, output equality and missing/extra multiplicities. This is an independent implementation check on the same finite inputs, not population validation.

## Frozen repairs and their limits

The integration arm was fixed before the first measurement at commit 1e1ec2e. For 20Nov it joined accepted aggregate keys back to the original payload rows. For Chicago/Flaredown it restored original group keys absent from the filtered aggregation, filling Boolean indicators with false. For Ada1_4 it removed an extra intermediate condition absent from the original target predicate. All original sources and first outputs remain unchanged.

Join-back changes fixed all 27 initially mismatching20Nov_2/3/4 comparisons. Removing the extra condition fixed all 9 Ada1_4 comparisons. Completing missing groups fixed5 Chicago_3 and18 Flaredown1_3/4 comparisons. However, indiscriminate completion introduced5 Chicago_2 and9 Flaredown1_1 mismatches: those optimized pipelines have no remaining residual, so restoring false-indicator groups also restores results the original postcondition would reject. Ada3_2 still differs in8 comparisons. No further repairs were added after seeing these outcomes.

These differences concern the released whole-pipeline expressions and the explicitly scaled inputs. They do not refute the paper's bisimulation theorem or its synthesis result for a UDF-level representation. Dtype and numeric behavior, joins, missing groups and the actual pipeline target all need their own integration contract.

## Useful application

Filter Boundary is a saved-evidence review desk: inspect each input configuration, choose the released or repair arm, compare missing and extra output rows, and export a review note. It should make regressions as accessible as fixes. A future candidate could restore only missing groups that satisfy the original postcondition, but that refinement was not measured in this frozen study and is not presented as a result.

## Source and scope

Robert Zhang, Eric Hayden Campbell, Dixin Tang and Isil Dillig, *Optimal Predicate Pushdown Synthesis*, PLDI 2026, arXiv2604.13351v3. All 45 pages, proof appendices,9 figures and7 tables were reviewed. The paper's guarantees are relative to finite predicate universes, and the source benchmark suite was selected for feasible pushdown opportunities. The MagicPush comparison is an applicability upper bound, not direct execution of the full unavailable tool.

This study does not rebuild the OCaml synthesizer, rerun Spark, or reproduce the 100-million-row source timing benchmark. One elapsed time per arm was recorded during concurrent molecular work, so no speedup claim is made. There is no population confidence interval. Two pre-collection AST compilation failures were corrected and recorded before freezing; no scientific outcomes existed at those failures. The first scientific collection completed without a restart. No email or form was sent.
