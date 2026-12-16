# Filter Boundary

An executable integration study and saved-evidence review application after Zhang, Campbell, Tang and Dillig's *Optimal Predicate Pushdown Synthesis* (PLDI 2026).

All 27 released pandas scripts were tested across nine scaled input configurations. The released pushed expressions agree with their original pipeline in 176 of 243 comparisons. The separately frozen integration-repair arm agrees in 221, with 59 fixes and 14 regressions. Both-empty agreements are visible. The repair is not safe to apply generally.

The website lets readers inspect missing/extra row witnesses, switch between arms, select every configuration in a comparison matrix, keep a local review note and export the saved case. It executes no arbitrary code and sends no review notes to a server.

Read [FINDINGS.md](FINDINGS.md) and [PROTOCOL.md](PROTOCOL.md) for the complete scope. An independent textual-source re-execution agreed with the collector's AST-based measurements on all 243 datasets. Original sources and first outputs remain unchanged. Timings are descriptive and do not support a performance claim.

## Use the saved application

Run `python3 scripts/check_saved.py`, `python3 scripts/build_site.py`, then `python3 -m http.server 8000 --directory _site`.

## Reproduce the bounded study

Use Python 3.11 in a separate environment and install `requirements.txt`. Retrieve the original source separately:

```sh
git clone https://github.com/utopia-group/pushdown.git upstream
git -C upstream checkout c49d5f0ac8aac2beeccecba47876efb541c2030f
```

`python study/collect.py` checks the source hashes and refuses to overwrite `first-results`. For a fresh reproduction, use a new checkout and move the supplied `first-results`, `analysis` and `qa/independent-validation.json` to a clearly named reference directory before running. Preserve those references and the original scientific seal. `python study/validate.py` independently re-executes the same source inputs. The first-results seal applies to the supplied original run, not a later timing reproduction.

The upstream code is retrieved separately rather than redistributed here. Its authors retain their attribution. Source: https://arxiv.org/abs/2604.13351v3 . Artifact: https://github.com/utopia-group/pushdown . This project does not rebuild Pusharoo synthesis, run Spark or replicate the paper's 100-million-row performance evaluation. Its baseline is the released pipeline expression, not an independently established intended query specification. No theorem-refutation claim is made.

Local native checks covered desktop and 390px layout, fixed and regressed comparisons, matrix/configuration navigation, notes, clear and download action. The download path was unavailable, so file contents remain unverified. Spoken screen-reader, operating-system reduced motion, exhaustive interactions and performance scores are not claimed.
