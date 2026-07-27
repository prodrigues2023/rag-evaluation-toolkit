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

| Issue | Deliverable | Status |
| --- | --- | --- |
| Evaluation runner | Dataset in, results out, with the judge cache | Done — [runner.py](./src/rageval/runner.py) |
| Retrieval metrics | Context recall, precision, MRR, nDCG — no judge required | Done — [metrics_retrieval.py](./src/rageval/metrics_retrieval.py) |
| Generation metrics | Faithfulness, answer relevance, refusal accuracy | Done — [metrics_generation.py](./src/rageval/metrics_generation.py), [judge.py](./src/rageval/judge.py) |
| HTML report | Per-slice breakdown, failing items with judge reasons | Done — live console, [console/index.html](./console/index.html) |
| CI integration | GitHub Action with a threshold gate and a PR comment | Done — [.github/workflows/ci.yml](./.github/workflows/ci.yml) |
| ADR-0006 | Regression gating policy | Done — [ADR-0006](./docs/adr/0006-regression-gating-policy.md) |
| Cost reporting | Judge spend per run, projected monthly | Done — [docs/cost-model.md](./docs/cost-model.md) |

**Exit criteria met** — `make up` then click "Run evaluation" (or `make eval`) scores the
30-item worked example against the reference system in well under five minutes, no API key
required (stub judge by default). Measured result:

| Metric | Value |
| --- | --- |
| Context recall | 0.725 |
| Context precision | 0.681 |
| MRR | 0.717 |
| nDCG | 0.703 |
| Faithfulness | 1.000 |
| Answer relevance | 0.382 |
| Citation validity | 1.000 |
| Refusal accuracy | 0.767 |

**Faithfulness = 1.000 is a disclosed artifact of the stub, not a claim of a perfect
system**: the reference system's answers are extractive (a literal sentence from a retrieved
passage), so every answered item is faithful by construction under the stub judge — a real
generator would need the real (Claude) judge to produce a meaningful faithfulness number.
Refusal accuracy (0.767) and context recall (0.725) are the numbers that actually reflect
this reference system's real behavior.

**A real precision/recall trade-off in refusal behavior, found and reported honestly, not
hidden behind an aggregate:** the first version of the reference system answered 3 of 6
unanswerable questions confidently from unrelated content — "What is the maximum bonus an
engineer can earn?" matched only the single word "engineer" against an unrelated security
passage and answered from it. Raising the retrieval floor fixed those three (unanswerable
slice refusal accuracy: 0.5 → 0.83) but cost correctness on some short and adversarial-phrasing
questions that legitimately have thin lexical footprints (adversarial phrasing: 1.0 → 0.5;
ambiguous: 0.5 → 0.25). **This is exactly what per-slice reporting exists to surface**
(ADR-0002): a single aggregate score would show a small net change and hide that two
different failure modes traded places. Full numbers and the specific queries in each
direction are in the [console](#) after running `make eval`.

**A second real bug, caught by the toolkit's own judge cache:** [ADR-0003](./docs/adr/0003-llm-as-judge.md)
says to cache judge results by `(item, system version, judge version)` — implemented
literally at first, and a rerun after the retrieval-floor change above reported **zero fresh
judge calls**, silently serving cached faithfulness scores for answers that had visibly
changed, because `systemVersion` is a hand-maintained constant nobody bumped. Fixed by
folding a hash of the actual `(question, context, answer)` content into the cache key:
identical content still cache-hits (ADR-0003's cost goal intact), but any content change now
forces a fresh judge call whether or not a version string was updated. Verified: an unchanged
rerun now correctly reports 0 fresh calls; a content-changing code change correctly reports
fresh calls again.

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
