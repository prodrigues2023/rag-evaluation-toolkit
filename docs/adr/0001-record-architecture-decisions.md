# ADR-0001: Record architecture decisions in ADRs

- **Status:** Accepted
- **Date:** 2026-07-23

## Context

This repository is a methodology before it is a tool. Its value is the reasoning behind the
choices — which metrics, which thresholds, which judge — because those choices are the part a
reader must adapt to their own context.

Evaluation methodology is unusually prone to losing its reasoning. A threshold of 0.90 looks
like a fact once it is in a configuration file. Six months later nobody remembers whether it
was derived from a human agreement study or picked because it sounded right, and the team
cannot tell whether a score of 0.89 is a real problem.

## Decision

Every significant methodological decision is recorded as a numbered ADR in `docs/adr/`, using
Michael Nygard's format: context, decision, consequences.

A decision is significant if changing it would change the numbers the toolkit reports, or the
conclusions drawn from them. Choosing a judge model qualifies. Choosing a chart library does
not.

ADRs are immutable once accepted. A decision that changes is superseded by a new ADR, and the
original is marked `Superseded by ADR-XXXX`.

**Thresholds in particular must cite their basis** — a human agreement study, published
results, or an explicitly provisional starting point. A threshold with no stated basis is a
guess, and it should be labelled as one.

## Consequences

**Positive**

- A reader can tell which numbers are measured and which are provisional, which is the
  difference between adopting the methodology and copying it blindly.
- Adapting the methodology to a different domain becomes possible, because the reasoning that
  produced each choice is visible.
- Disagreement becomes reviewable: an issue can target a specific ADR.

**Negative**

- An ADR costs time, and some decisions will be documented after the fact — losing the
  alternatives, which were the valuable part.
- Several thresholds here are explicitly provisional pending the Milestone 4 agreement study.
  Readers who skip the ADRs will treat them as established, which is precisely the failure
  this process exists to prevent.
