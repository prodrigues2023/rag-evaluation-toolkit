# Roadmap

Four milestones. Each ships something usable on its own — the methodology is valuable before
the tooling exists.

Track these as GitHub Milestones.

---

## Milestone 1 — Methodology (docs only)

**Goal:** a team can evaluate their RAG system by hand, correctly, using only what is here.

| Issue | Deliverable |
| --- | --- |
| Write context document | Problem, users, scope, explicit non-goals |
| Metrics reference | Every metric: what it detects, what it misses, target |
| Golden dataset guide | Sizing, composition, sources, maintenance, honest cost |
| Evaluation pipeline diagrams | The run, the cadences, required result fields |
| ADR-0001 | Record architecture decisions in ADRs |
| ADR-0002 | Metric set and thresholds |
| ADR-0003 | LLM as judge |
| ADR-0004 | Dataset construction and maintenance |

**Exit criteria:** every metric states what it does *not* detect, and every threshold cites
its basis or is marked provisional.

---

## Milestone 2 — Contracts

**Goal:** the formats are specified, so results are portable and comparable across teams.

| Issue | Deliverable | Status |
| --- | --- | --- |
| Dataset schema | JSON Schema with examples for every slice | Done — [dataset-item.json](./contracts/schemas/dataset-item.json) |
| System adapter interface | What a system must expose to be evaluated | Done — [system-response.json](./contracts/schemas/system-response.json) |
| Result format | Scores, per-slice breakdown, provenance, cost | Done — [result.json](./contracts/schemas/result.json) |
| ADR-0005 | Result format and report specification | Done — [ADR-0005](./docs/adr/0005-result-format-and-report-specification.md) |
| Judge prompt library | Versioned prompts, one per metric | Done — [docs/judge-prompts](./docs/judge-prompts) (faithfulness, answer relevance, answer correctness — the three judge-scored metrics; the rest need no judge, per metrics.md) |
| Worked example dataset | 30 items over a public corpus, all slices represented | Done — [examples/](./examples), all six slices at their target proportions |

**Exit criteria met** — every schema validates against the JSON Schema 2020-12 meta-schema
with examples that validate against it, and all 30 worked-example items validate against
`dataset-item.json`. Two independent implementations could produce interchangeable results:
a system under test only has to expose `SystemResponse`'s five required fields (notably
`retrievedPassageIds` separate from the final answer — a hard requirement, not optional,
since it's what makes the retrieval/generation split in ADR-0002 computable at all), and a
runner only has to consume `DatasetItem`s and emit a `Result`.

---

## Milestone 3 — Toolkit

**Goal:** `uv run rag-eval` and you have numbers.

| Issue | Deliverable |
| --- | --- |
| Evaluation runner | Dataset in, results out, with the judge cache |
| Retrieval metrics | Context recall, precision, MRR, nDCG — no judge required |
| Generation metrics | Faithfulness, answer relevance, refusal accuracy |
| HTML report | Per-slice breakdown, failing items with judge reasons |
| CI integration | GitHub Action with a threshold gate and a PR comment |
| ADR-0006 | Regression gating policy |
| Cost reporting | Judge spend per run, projected monthly |

**Exit criteria:** a first-time reader evaluates the sample system against the sample dataset
in under five minutes.

---

## Milestone 4 — Validation

**Goal:** demonstrate that the numbers track human judgement. Without this, the toolkit
produces confident output of unknown value.

| Issue | Deliverable |
| --- | --- |
| Human agreement study | 100+ items labelled by hand; Cohen's kappa per metric, published |
| Threshold calibration | Replace the provisional thresholds in ADR-0002 with measured ones |
| Judge model comparison | Agreement and cost across judge models |
| Variance study | Noise floor across repeated runs — the minimum detectable change |
| Drift monitoring | Sampled production faithfulness, with an alerting design |
| Published baselines | Results for a reference system on a public corpus |

**Exit criteria:** every threshold cites a measured basis, and the noise floor is published so
teams can tell a regression from a fluctuation.
