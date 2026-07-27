# ADR-0006: Regression gating policy

- **Status:** Accepted
- **Date:** 2026-07-27

## Context

ADR-0002 sets provisional thresholds (context recall > 0.90, faithfulness > 0.90, and so on)
and says plainly that they are informed starting points, not measured optima, pending
Milestone 4's human-agreement calibration. Gating CI on an uncalibrated absolute threshold
today would mean blocking pull requests on a number nobody has shown means anything yet —
exactly the "confidently meaningless" failure ADR-0003 warns an uncalibrated judge produces,
applied to a threshold instead of a judge.

But [context.md](../context.md)'s constraint #1 requires the smoke suite to gate CI now, in
under two minutes, not after Milestone 4 finishes. Something has to gate in the meantime.

## Decision

**CI gates on regression against a stored baseline, per metric, never on ADR-0002's absolute
thresholds until Milestone 4 replaces them with calibrated ones.**

- Each run's `overallByMetric` (per-metric averages, never a single combined score — ADR-0002)
  is compared against a baseline captured from a prior accepted run.
- A metric that drops by more than a small tolerance fails the gate; a smaller drop is
  treated as noise, not a regression — the same reasoning
  [semantic-search-api](https://github.com/prodrigues2023/semantic-search-api)'s and
  [rag-reference-architecture](https://github.com/prodrigues2023/rag-reference-architecture)'s
  own regression gates apply to their metrics.
- The first run against a new dataset version or system version has no baseline to compare
  against; it becomes the new baseline rather than failing or being skipped, so the gate is
  self-bootstrapping instead of requiring a manual baseline-setting step.
- **Absolute thresholds remain published in ADR-0002 as targets to watch, not gates to
  enforce**, until Milestone 4's human-agreement study replaces "> 0.90, provisional" with a
  number that has a measured relationship to human judgement.
- The baseline is versioned alongside the dataset and judge-prompt versions it was measured
  against (ADR-0005's provenance block) — a baseline captured under `faithfulness-v1` does
  not silently carry over once the prompt library moves to `v2`.

## Consequences

**Positive**

- CI gates from day one, satisfying the two-minute-smoke-suite constraint, without waiting
  for a calibration study that has its own real cost (ADR-0003: a person-day, repeated
  whenever the judge changes).
- A regression is caught relative to the team's *own* prior state, which is actionable
  regardless of whether the absolute threshold turns out to be well-calibrated later.
- Self-bootstrapping baselines mean adopting the toolkit on a new system or dataset needs no
  separate "first, go set a baseline" step.

**Negative**

- A regression gate has no opinion on whether the *starting point* was ever good — a system
  that was mediocre when the baseline was captured stays gated at mediocre, and only ADR-0002's
  absolute thresholds (once calibrated) would catch that. Watching those published targets
  alongside the regression gate is a discipline, not an automatic enforcement, until Milestone 4.
- A baseline captured from a single run inherits the judge's non-determinism (ADR-0003) as
  noise in the comparison; the tolerance absorbs some of this but a genuinely noisy metric
  can still produce a false pass or false regression on an unlucky run.
- Tying the baseline to dataset and judge-prompt versions means a deliberate dataset or prompt
  change requires deliberately re-baselining — the right behavior, but a step a team can
  forget, silently comparing new numbers against an incompatible old baseline if they do.
