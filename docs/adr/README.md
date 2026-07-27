# Architecture Decision Records

Decisions are numbered, immutable once accepted, and superseded rather than edited.
See [ADR-0001](./0001-record-architecture-decisions.md) for the process itself.

| ADR | Title | Status |
| --- | --- | --- |
| [0001](./0001-record-architecture-decisions.md) | Record architecture decisions in ADRs | Accepted |
| [0002](./0002-metric-set.md) | Metric set and thresholds | Accepted |
| [0003](./0003-llm-as-judge.md) | LLM as judge | Accepted |
| [0004](./0004-dataset-construction.md) | Dataset construction and maintenance | Accepted |
| [0005](./0005-result-format-and-report-specification.md) | Result format and report specification | Accepted |
| [0006](./0006-regression-gating-policy.md) | Regression gating policy | Accepted |

## How the accepted decisions fit together

Each rests on the one before it:

- **0004** produces the dataset. Without the unanswerable slice, refusal accuracy cannot be
  measured at all.
- **0002** selects what to measure against that dataset, and pairs faithfulness with refusal
  accuracy so neither can be gamed alone.
- **0003** provides the judgement those metrics need, and the calibration that makes the
  resulting numbers mean something.

The dependency runs in one direction and it is unforgiving: an uncalibrated judge (0003)
applied to a synthetic-heavy dataset (0004) produces confident numbers with no relationship to
system quality. Both failures are invisible in the output — the report looks identical either
way.

## A note on the thresholds

Every threshold in ADR-0002 is marked provisional. They are informed starting points, not
measured optima, and Milestone 4 calibrates them against human agreement.

If you adopt this methodology, adopt the *structure* — the retrieval/generation split, the
faithfulness/refusal pairing, the per-slice reporting — and derive your own numbers. A
threshold that fits one corpus and one risk tolerance rarely fits another.

## Template

```markdown
# ADR-XXXX: Title

- **Status:** Proposed | Accepted | Superseded by ADR-YYYY
- **Date:** YYYY-MM-DD

## Context

The forces at play: the requirement, the constraints, the options considered and why each
was or was not viable.

## Decision

What was decided, in the active voice. What was deliberately deferred. Any threshold must
cite its basis.

## Consequences

**Positive** — what this buys.

**Negative** — what it costs, and what you will have to live with. An ADR with no negative
consequences has not been thought through.
```

## Disagreeing with a decision

Open an issue titled `ADR-XXXX: <your objection>`. Evidence from a different corpus or domain
is the most useful kind — the thresholds here need exactly that to stop being provisional.
