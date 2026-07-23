# ADR-0004: Dataset construction and maintenance

- **Status:** Accepted
- **Date:** 2026-07-23

## Context

Every metric in this toolkit is a function of the dataset. A well-implemented metric computed
against a bad dataset reports a precise number about nothing, and the precision makes it more
dangerous than no measurement at all.

Two failure modes dominate:

**The dataset never gets built.** Labelling is unglamorous and expensive, so it is scheduled
after the interesting work and never happens. The team ships without measurement.

**The dataset is built badly.** Questions are generated from the documents, which inflates
retrieval scores because the question was written from the passage that answers it. Or the
dataset contains only questions the system handles, because they were written by the people
who built it.

Options considered:

1. **Fully hand-written by domain experts.** Highest quality, weeks of expert time, usually
   never finished.
2. **Fully synthetic from the corpus.** Fast, scalable, and systematically optimistic — it
   measures the system against questions shaped like its own documents.
3. **Production logs only.** Real distribution, real phrasing. Requires a system already in
   production, and contains almost no unanswerable questions because users stop asking what
   never works.
4. **Layered: production sample, expert hard cases, synthetic for coverage, hand-written
   adversarial.** More process; each source covers another's blind spot.

## Decision

Build the dataset in **layers, in priority order**, and start measuring before it is finished.

**Composition** is specified in [golden-dataset.md](../golden-dataset.md). The binding
constraint is the **20% unanswerable slice** — a dataset without it cannot detect a system that
fabricates an answer to everything, which is the failure users report most and trust least.

**Start at 100 items without reference answers.** That supports context recall, faithfulness,
and refusal accuracy — three of the four core metrics in
[ADR-0002](./0002-metric-set.md) — at roughly a third of the cost of a full dataset. Reference
answers are added later, for the slices where correctness needs measuring. A dataset in use
this month is worth more than a better one that arrives in six.

**Ground truth references passage ids, never passage text.** Text-based ground truth silently
stops matching after a re-chunk, and the failure looks like a retrieval regression. Passage
ids survive it.

**Synthetic items are capped at 30% of the set and require human review.** Uncapped synthetic
generation produces a set whose questions are paraphrases of the passages that answer them.
Retrieval scores rise, real quality does not, and the discrepancy is invisible until
production.

**The evaluation set is never tuned on.** A separate development set exists for iteration.
Fixing a specific evaluation item converts the metric into a measure of memory. This rule is
easy to state and constantly violated under deadline pressure, so the toolkit records which
set produced each result.

**The dataset is versioned, and every result records its version.** Comparing a score against
one produced on a different dataset version is meaningless, and it happens constantly when the
version is not recorded.

**Incidents become dataset items.** Every production failure is added within a week. This is
the highest-value maintenance available: it makes the dataset converge on where the system is
genuinely weak, rather than where the team guessed.

**Quarterly review.** Documents change. An item whose ground truth quietly became wrong reports
a failure that is not real — or a pass that is not.

## Consequences

**Positive**

- Measurement starts in weeks rather than months, which is the difference between having
  evaluation and intending to.
- The unanswerable slice makes fabrication visible from the first run.
- Passage-id ground truth survives re-chunking, so retrieval experiments stay comparable.
- Incident-driven growth means the dataset improves fastest where it matters most.

**Negative**

- Layered construction is more process than a single source, and process erodes. Without a
  named owner the quarterly review will not happen and the set will decay silently.
- The 30% synthetic cap slows dataset growth, and there will be pressure to lift it whenever
  coverage looks thin. Lifting it inflates scores in a way that is very hard to detect
  afterwards.
- Passage-id ground truth couples the dataset to the corpus's identifier scheme. If document
  ids are unstable, the dataset breaks — and stable ids are an assumption worth verifying
  before building on it.
- Starting without reference answers means answer correctness cannot be measured at first.
  This is an accepted gap, not an oversight.
- The no-tuning rule requires discipline nobody can enforce technically. Recording which set
  produced each result makes a violation visible after the fact, which is the best available
  control.
