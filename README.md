# RAG Evaluation Toolkit

> How to know whether your RAG system actually works — metrics that mean something, a golden
> dataset you can maintain, and a judge you can trust. Documented first, implemented in the open.

[![Phase](https://img.shields.io/badge/phase-2%20contracts-blue)](./ROADMAP.md)
[![ADRs](https://img.shields.io/badge/ADRs-5-green)](./docs/adr)
[![License](https://img.shields.io/badge/license-MIT-lightgrey)](./LICENSE)

Almost every RAG system is evaluated the same way: somebody on the team asks it fifteen
questions, the answers look reasonable, and it ships. Three months later a user finds a
confidently wrong answer, and nobody can say whether the system got worse, whether it was
always like this, or whether last week's prompt change caused it.

The gap is not tooling. Libraries for computing RAG metrics already exist. The gap is
knowing **which metrics to compute, what a passing score is, how to build a dataset worth
measuring against, and how much to trust a language model that grades its own family's
work.** That is what this repository is about.

**Português:** [README.pt-BR.md](./README.pt-BR.md)

---

## What is here today

| Area | Status | Link |
| --- | --- | --- |
| Context & scope | Done | [docs/context.md](./docs/context.md) |
| Metrics reference | Done | [docs/metrics.md](./docs/metrics.md) |
| Golden dataset guide | Done | [docs/golden-dataset.md](./docs/golden-dataset.md) |
| Evaluation pipeline | Done | [docs/diagrams](./docs/diagrams) |
| Architecture Decision Records | 5 published | [docs/adr](./docs/adr) |
| Contracts (dataset schema, system-response interface, result format, judge prompts, worked example) | Done — Phase 2 | [contracts/schemas](./contracts/schemas) · [docs/judge-prompts](./docs/judge-prompts) · [examples/](./examples) |
| Toolkit implementation | Planned — Phase 3 | [ROADMAP.md](./ROADMAP.md) |

## The four questions this answers

| Question | Where |
| --- | --- |
| Which metrics, and what does a passing score look like? | [metrics.md](./docs/metrics.md), [ADR-0002](./docs/adr/0002-metric-set.md) |
| How do I build a dataset without labelling for three months? | [golden-dataset.md](./docs/golden-dataset.md), [ADR-0004](./docs/adr/0004-dataset-construction.md) |
| Can I trust an LLM to grade the output? | [ADR-0003](./docs/adr/0003-llm-as-judge.md) |
| How do I stop a bad change from shipping? | [ROADMAP.md](./ROADMAP.md), Milestone 3 |

## The one idea worth taking away

**Separate retrieval failures from generation failures.** A single end-to-end score tells you
the system is at 72% and nothing else. Splitting the pipeline tells you whether the right
passage was never retrieved — a chunking or retrieval problem — or whether it was retrieved
and the model ignored it — a prompting or model problem. Those have completely different
fixes, and an aggregate score hides which one you have.

Every metric in [metrics.md](./docs/metrics.md) is classified by which half of the pipeline
it diagnoses.

## Why documented first

Evaluation code is easy to write and easy to write *wrongly* — a metric computed against a
dataset the system was tuned on reports a number that means nothing at all. The methodology
has to be right before the tooling is worth building, so the methodology is what ships first.

## Roadmap

Four phases, tracked as GitHub milestones. See [ROADMAP.md](./ROADMAP.md).

1. **Methodology** — metrics, thresholds, dataset guidance, judge calibration — done
2. **Contracts** — dataset schema, result format, report specification — done
3. **Toolkit** — runner, metric implementations, HTML report, CI integration
4. **Validation** — judge agreement study, published baselines, drift monitoring

## Related

- [rag-reference-architecture](https://github.com/prodrigues2023/rag-reference-architecture) — the system this toolkit is designed to evaluate
- [ai-solution-architecture-kit](https://github.com/prodrigues2023/ai-solution-architecture-kit) — governance artefacts, including where evaluation evidence is required
- [event-driven-dotnet-reference](https://github.com/prodrigues2023/event-driven-dotnet-reference) — reliable messaging between services

## Author

Paulo Roberto Franco Rodrigues — AI Solutions Architect.
Twenty years in distributed systems; recently designing cloud-native AI platforms on AWS and
Azure, including RAG systems in production at an enterprise bank and an insurer.
[LinkedIn](https://linkedin.com/in/paulo-roberto-franco-rodrigues)

## License

MIT — see [LICENSE](./LICENSE).
