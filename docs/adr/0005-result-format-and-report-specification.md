# ADR-0005: Result format and report specification

- **Status:** Accepted
- **Date:** 2026-07-27

## Context

Three accepted decisions are unenforceable without a concrete shape. ADR-0004's dataset
composition (slices, the unanswerable share, ground-truth passage ids) needs a schema two
teams can both target. ADR-0002's retrieval/generation split and ADR-0003's judge calibration
both need a *system under test* to expose something evaluable — the toolkit has no runtime
access to a team's RAG pipeline, only whatever contract that pipeline agrees to implement.
And a result has to carry everything ADR-0002's reporting rules require (per-slice, never a
single aggregate, dataset version and judge version alongside every score) or a report can
quietly drop the parts that make it trustworthy.

## Decision

**Three formats: a dataset-item schema, a system-response schema a system under test must
produce per question, and a result schema that bundles per-item scores, per-slice
aggregates, and provenance as one document — never split.**

- **`DatasetItem`** matches [golden-dataset.md](../golden-dataset.md)'s field table exactly:
  `ground_truth_passages` is a list of **passage ids, not text** — deliberately, since
  re-chunking a corpus changes chunk text but not stable ids, and a text-matched dataset
  silently stops matching the moment chunk boundaries move. `slice` is a closed enum (the six
  composition slices); `answerable` is required on every item, not just the unanswerable
  slice, because refusal accuracy needs the negative class labeled explicitly, not inferred
  from an absent field.
- **`SystemResponse`** is the minimum a system under test must produce for one question to be
  evaluable at all: `retrievedPassageIds` (ordered, for context recall/precision/MRR/nDCG —
  no judge required per [metrics.md](../metrics.md)), `answer` and `refused` (for
  faithfulness, answer relevance, and refusal accuracy), `citedPassageIds` (for citation
  validity), and `latencyMs`/`costUsd` (the operational metrics). A system that cannot expose
  `retrievedPassageIds` separately from the final answer cannot be evaluated on the
  retrieval/generation split ADR-0002 is built around — this is a hard requirement, not
  a nice-to-have, and a system without it needs plumbing changes before evaluation, not a
  weaker toolkit.
- **`Result`** bundles per-item scores, per-slice aggregates, and a `provenance` block
  (dataset version, system version, judge model + judge prompt version, timestamp, run cost)
  as one document. ADR-0002 requires the dataset and judge versions travel with every score;
  bundling makes reporting a score without them the harder path, not the easier one — the
  same reasoning [vector-db-benchmark](https://github.com/prodrigues2023/vector-db-benchmark)'s
  ADR-0006 applies to its own result format.
- **Judge prompts are a versioned library**, one file per judge-scored metric
  (`docs/judge-prompts/<metric>-v<N>.md`), each following ADR-0003's decompose-then-score
  structure (extract claims, judge each against context, aggregate) and each producing
  structured output with a per-claim reason. A prompt change is a new version, never an edit
  in place — the same immutability discipline as an ADR, for the same reason: a silently
  changed judge makes every historical result incomparable.
- **A worked example dataset** (`examples/`) — 30 items over a small sample corpus, every
  slice represented in roughly ADR-0004's proportions — exists so Milestone 3's toolkit has
  something to run against on day one, and so this ADR's claim ("two independent
  implementations could produce interchangeable results") is checkable rather than asserted.

## Consequences

**Positive**

- A system under test and an evaluation runner can be built independently against
  `SystemResponse` and `Result` without coordinating implementation details — the exit
  criterion this milestone is measured against.
- Passage-id ground truth survives re-chunking, so a dataset does not silently rot every time
  chunk boundaries change.
- Bundling provenance into `Result` makes ADR-0002's reporting rules the path of least
  resistance instead of a discipline someone has to remember.

**Negative**

- Requiring `retrievedPassageIds` as a first-class, separately-exposed field is a real
  integration cost for a system whose retrieval and generation are not already separable in
  its own logging — exactly the plumbing ADR-0002's stage-split assumes exists.
- A versioned judge-prompt library is one more artifact to keep in sync with the dataset and
  the result schema; a prompt bumped without a corresponding version bump reproduces the
  "silently changed judge" failure ADR-0003 warns about, just one layer down.
- The worked example dataset is necessarily small (30 items) and synthetic-leaning — it
  demonstrates the format, not a production-scale evaluation; using it as a real regression
  gate would repeat the mistake [golden-dataset.md](../golden-dataset.md) warns against
  (measuring nothing well because volume substituted for coverage).
