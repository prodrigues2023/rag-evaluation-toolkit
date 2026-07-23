# Context and scope

## The problem

A team ships a RAG system. Someone asks how good it is. The honest answer is that nobody
knows — the system was validated by asking it a handful of questions and judging the answers
by eye.

That leaves the team unable to answer any of the questions that follow:

- Did last week's prompt change make things better or worse?
- Is the new embedding model worth the migration cost?
- A user reports a wrong answer. Is this typical or exceptional?
- Retrieval quality is degrading. When did it start?
- Is the system good enough to expose to customers?

None of these are answerable without measurement, and measurement without a methodology
produces numbers that mislead more than silence would.

## Users

| User | Need |
| --- | --- |
| Engineer | Know whether a change helped, before merging it |
| Tech lead | A gate that blocks a regression from reaching production |
| Architect | Evidence for a review board that the system meets its quality bar |
| Product owner | A trend line, and a defensible answer to "is it good enough yet" |

## In scope

- A metric set that distinguishes retrieval failures from generation failures ([metrics.md](./metrics.md))
- Guidance on building and maintaining a golden dataset ([golden-dataset.md](./golden-dataset.md))
- Using a language model as a judge, with the calibration that makes it trustworthy ([ADR-0003](./adr/0003-llm-as-judge.md))
- Regression gating in CI
- Drift monitoring after launch
- A report format a non-specialist can read

## Explicitly out of scope

Deliberate exclusions:

- **Building a metric library from scratch.** Established implementations exist and are
  adequate. The contribution here is which metrics to use, at what thresholds, against what
  data — not another implementation of cosine similarity.
- **Model benchmarking.** Public leaderboards measure models on public tasks. They tell you
  nothing about your corpus, and a model that tops a leaderboard can be worse on your data.
- **Safety, bias, and red-teaming.** Genuinely important and genuinely a different discipline.
  See the [threat model](https://github.com/prodrigues2023/ai-solution-architecture-kit/blob/main/templates/threat-model-ai.md) in the governance kit.
- **Fine-tuning or optimisation.** This measures; it does not improve. Improvement is a
  separate loop that consumes these measurements.
- **Agent evaluation.** Multi-step tool-using agents need trajectory-level evaluation, which is
  a different problem.

## Key constraints

1. **Runs in CI.** The smoke suite completes in under two minutes on a pull request, or it will
   be disabled within a month.
2. **Judge cost is bounded and reported.** Evaluation that costs more than serving is
   evaluation that gets switched off.
3. **Every metric is actionable.** If a score drops and nobody knows what to change, the metric
   does not belong in the suite.
4. **Results are reproducible.** Same dataset version, same system version, same result —
   within a stated tolerance, since a judge is not deterministic.
5. **The dataset is versioned and never tuned on.** See [golden-dataset.md](./golden-dataset.md).

## Related documents

- [Metrics reference](./metrics.md) — what to measure and what each metric misses
- [Golden dataset](./golden-dataset.md) — how to build one without stalling
- [Diagrams](./diagrams) — the evaluation pipeline
- [ADRs](./adr) — the decisions and their reasoning
