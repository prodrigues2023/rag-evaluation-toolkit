# ADR-0002: Metric set and thresholds

- **Status:** Accepted
- **Date:** 2026-07-23

## Context

Evaluation suites fail in two opposite ways. They measure one aggregate score, which tells you
something is wrong but never what — or they measure twenty metrics, which nobody reads and
which disagree with each other, so the team reverts to judging by eye.

The suite has to be small enough to read at a glance and diagnostic enough to point at a fix.

The pipeline has two halves that fail independently: retrieval can miss the passage, or
generation can ignore the passage it was given. These have entirely different remedies —
chunking and search on one side, prompt and model on the other. Any metric set that cannot
distinguish them sends teams to tune the wrong half, which is the most common wasted effort in
RAG work.

Options considered:

1. **Single end-to-end correctness score.** One number, easy to report, undiagnostic. Answers
   "is it working" and never "what do I change".
2. **Full published metric suite.** Everything the libraries offer. Comprehensive, unreadable,
   and expensive — several metrics require multiple judge calls per item.
3. **A core set split by pipeline stage, with an optional extended set.** Four metrics gate;
   the rest are computed on demand when the core set flags a problem.

## Decision

A **four-metric core set**, split by stage, with the rest available but not gating.

| Metric | Stage | Threshold | Basis |
| --- | --- | --- | --- |
| Context recall | Retrieval | > 0.90 | Provisional — it is the ceiling on everything downstream |
| Faithfulness | Generation | > 0.90 | Provisional — pending the agreement study |
| Refusal accuracy | Generation | > 0.95 correct refusal, < 0.05 false refusal | Provisional |
| Cost per query | Operational | Set per project | From the business case |

**Refusal accuracy is in the core set deliberately**, and this is the least conventional part
of the decision. Faithfulness alone is trivially maximised by refusing everything. Without a
paired metric penalising unnecessary refusal, a system can optimise itself into uselessness
while every dashboard stays green. The two must gate together.

**Extended metrics** — context precision, answer relevance, answer correctness, MRR, nDCG,
citation validity — are computed on demand, when a core metric fails and the cause needs
narrowing, or when comparing configurations.

**Reporting rules:**

- Never report a single aggregate across the whole suite. It reintroduces exactly the problem
  this decision exists to avoid.
- Always report per slice ([golden-dataset.md](../golden-dataset.md)). An overall 0.88 hiding
  0.55 on the unanswerable slice is the failure mode that matters most.
- Always report the dataset version and the judge model version alongside the scores. A result
  without them is not comparable to any other result.

**All thresholds above are provisional.** They are informed starting points, not measured
optima. Milestone 4 calibrates them against human agreement, and this ADR is superseded then.

## Consequences

**Positive**

- Four numbers fit in a pull request comment and can be read in ten seconds, which is what
  determines whether anyone reads them at all.
- The retrieval/generation split points directly at the half of the pipeline that needs work.
- Bounded judge cost: the core set is one to two judge calls per item, so a 200-item suite is
  affordable nightly.
- Refusal accuracy closes the loophole that makes faithfulness gameable.

**Negative**

- Four metrics miss things. Answer relevance failures — grounded, on-topic-sounding answers
  that do not address the question — pass the core set. The extended set exists for this, but
  it only runs when something else already flagged a problem.
- Context recall requires ground-truth passage labels, which is the expensive part of dataset
  construction. Teams without labels cannot use the core set as specified, and the fallback of
  judging retrieval with an LLM is weaker.
- Provisional thresholds will be treated as authoritative by readers who skip this ADR. The
  basis column exists to reduce that, and will not eliminate it.
- Per-slice reporting produces more numbers than a single score, which is the point, but it
  does raise the bar for whoever reads the report.
