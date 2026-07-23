# ADR-0003: LLM as judge

- **Status:** Accepted
- **Date:** 2026-07-23

## Context

Faithfulness, answer relevance, and correctness all require judging whether one piece of text
supports or matches another. There is no arithmetic for this.

The options are a human, a smaller trained model, or a language model. Humans are accurate and
too slow to gate a pull request. That leaves a model judging a model, which is uncomfortable
for good reasons:

- **Self-preference.** A model tends to rate its own outputs, and outputs from its own family,
  more favourably.
- **Position and verbosity bias.** Judges favour the first option presented, and longer, more
  confident answers.
- **Non-determinism.** The same input can produce a different score, so a regression may be
  noise.
- **Cost.** A judge call per metric per item, on a large model, is not free — and evaluation
  that costs more than serving gets switched off.

Options considered:

1. **Human evaluation only.** Accurate, unusable as a gate. Days of turnaround per run.
2. **LLM judge, uncalibrated.** Fast, cheap, and produces numbers nobody should act on because
   nobody knows how well they track human judgement.
3. **LLM judge, calibrated against human labels, with humans retained for a sample.** Slower to
   set up; the numbers mean something afterwards.
4. **Fine-tuned smaller judge.** Cheap per call, requires a labelled training set, and drifts
   from the target when the domain shifts.

## Decision

Use an **LLM judge, calibrated against human labels, with a permanent human sample**.

**Judge model.** A different model family from the one under evaluation, wherever the
deployment allows it. This does not eliminate self-preference — it reduces the most obvious
case. Pin the version: a judge that silently changes underneath you makes every historical
result incomparable, and the change will not announce itself.

**Prompting.** Decompose before scoring: extract atomic claims, then judge each claim against
the context, then aggregate. A single "rate this answer 1–5" call is the least reliable
possible design, and it is the most common one. Require a structured output with a reason per
claim — the reasons are what make a failure debuggable, and they are frequently more useful
than the score.

**Determinism.** Temperature zero, fixed seed where supported. Accept that repeatability is
approximate and quantify it: report the variance across three runs of the smoke suite, and
treat a change smaller than that variance as noise rather than signal.

**Calibration — the part that makes this legitimate.** Before the judge gates anything, have a
human label a sample of at least 100 items, and measure agreement between judge and human.
Report Cohen's kappa. Below 0.6, the judge is not fit to gate and the prompt needs work.
Re-run the study whenever the judge model or the judge prompt changes.

**Permanent human sample.** Ten to twenty items per release, reviewed by a person. This is not
redundancy — it is the only mechanism that detects the judge drifting away from human
judgement over time, and without it calibration is a one-off claim about the past.

**Cost control.** The core set is one to two judge calls per item. Cache judge results keyed by
(item, system version, judge version), so re-running an unchanged suite is nearly free. Report
evaluation cost in every run: an evaluation whose cost is invisible is an evaluation that gets
cancelled by surprise.

## Consequences

**Positive**

- Evaluation runs in minutes, which is what makes gating a pull request possible.
- Calibration converts "the judge said 0.91" into a statement with a known relationship to
  human judgement — the difference between a measurement and a number.
- Claim-level reasons make failures actionable, not just visible.
- Caching makes repeated runs cheap enough to run nightly without a budget conversation.

**Negative**

- **The judge is a dependency with its own failure modes**, and they are not always obvious.
  A judge prompt change can shift every score without any change to the system under test,
  which is why the judge prompt is versioned alongside the dataset.
- Calibration costs a person a day, and it must be repeated whenever the judge changes. Teams
  will be tempted to skip it, and an uncalibrated judge is confidently meaningless.
- Kappa above 0.6 is a usability bar, not a guarantee. The judge will still disagree with
  humans on roughly the hardest cases — which are exactly the cases that matter most.
- Using a different model family is not always possible in a restricted enterprise environment.
  Where it is not, self-preference bias is present and must be disclosed in the report rather
  than quietly ignored.
- Evaluation cost scales with dataset size and metric count, and it is real money. The
  four-metric core set in [ADR-0002](./0002-metric-set.md) exists partly for this reason.
