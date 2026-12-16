# Dixin Tang: source reading and identity

Dixin Tang is currently listed as an Assistant Professor in UT Austin Computer Science. The department profile and linked personal page agree on identity. The contacted294 contains Lingjia Tang at Michigan; that is a different full name and institutional identity, not an alias match. No Dixin Tang identity appears in either the supplied exclusion record or the current register before intake. Gmail was not used.

Sources: https://www.cs.utexas.edu/people/faculty-researchers/dixin-tang and https://dx-tang.github.io/ . The personal page requests a form for undergraduate/master's research inquiries. No form, email or other contact was submitted. Its stated Fall2027PhD interest is not evidence of master's supervision or acceptance.

## Read source

Robert Zhang, Eric Hayden Campbell, Dixin Tang and Isil Dillig, *Optimal Predicate Pushdown Synthesis*, arXiv2604.13351v3 (27April2026), PLDI2026. All45pages/2473layouttextlines read to EOF, including proofs and AppendixB–D. All9figures on9pages were visually reviewed through3montages. All7tables were read; no chart digitization. Reading proofs is not independent mechanical proof checking.

The framework models pure deterministic left folds, with empty inputs yielding a distinguished undefined result. A valid decomposition preserves the lifted accepted output, not merely a predicate's Boolean truth. Its input filter may skip rows and its residual may weaken the original postcondition. The proof obligations are initialization, synchronized steps, stuttering on skipped rows, and final agreement.

Optimality is relative to fixed finite input/residual/invariant predicate universes. It is not a global optimum across all predicates, and logical weakness alone does not imply low evaluation cost. Solver unknowns/timeouts remain possible. External effects are outside the model unless included in accumulator state. Native numeric and null behavior require explicit implementation checks rather than assuming mathematical semantics transfer automatically.

The150benchmark cases span26UDFs, with27pandas and123Spark instances. Candidate postconditions were preselected for feasible optimization, then manually filtered. The100%reported success must not be generalized to arbitrary pipelines. The MagicPush comparison is an optimistic applicability bound based on structural conditions, not an execution of the unavailable complete tool. The source used100million synthetic rows, mixed distributions, an M3Max14core/36GB and600second synthesis timeouts. Those are source results, not new local measurements.

The public artifact is pinned at c49d5f0ac8aac2beeccecba47876efb541c2030f. Its root README was read fully. The default full experiment uses28hours and heavier dependencies; merely printing precomputed tables would not constitute a fresh reproduction. Its README notes a23versus22conditional-count correction; this readv3paper alreadyshows23, so version differences must be tracked rather than called a contradiction. No Docker or full synthesis has been run here.

## Next research design

Inspect all27released pandas programs and their generator before freezing a bounded executable comparison. Preserve the original sources. Explicitly separate scaled data generation from original100million-row timing claims, check both pipeline outputs and nonempty-output coverage, and retain exceptions rather than dropping failed cases. A practical extension should make optimization review evidence inspectable, including vacuous equivalence, nullable values and cost tradeoffs. Exact design, budget, adapters and primary outcome remain unfrozen; no new results are claimed.
