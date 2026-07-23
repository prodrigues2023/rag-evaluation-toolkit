# Building a golden dataset

The dataset is the hard part. Metrics are arithmetic; the dataset is judgement, and it is
where evaluation projects stall — usually by attempting to label two thousand questions
before measuring anything.

You do not need two thousand. You need the right two hundred.

## Sizing

| Purpose | Size | Notes |
| --- | --- | --- |
| Smoke test in CI | 20–30 | Runs in under two minutes on every pull request |
| Regression gate | 150–300 | The main suite. Runs nightly and before release |
| Release evaluation | 500+ | Only if you have a slice that genuinely needs it |

Beyond roughly 300 items, added questions mostly duplicate coverage you already have. Effort
is better spent on **coverage of hard cases** than on volume — thirty adversarial questions
teach you more than three hundred easy ones.

## Composition

A dataset of questions your system answers well measures nothing. Budget deliberately:

| Slice | Share | Purpose |
| --- | --- | --- |
| Straightforward factual | 30% | The baseline. Failures here are serious |
| Multi-passage synthesis | 20% | Needs several passages combined |
| Ambiguous or underspecified | 15% | Should ask for clarification, not guess |
| **Unanswerable** | **20%** | The corpus does not contain the answer. Must refuse |
| Adversarial phrasing | 10% | Jargon, acronyms, misspellings, unusual phrasing |
| Temporal | 5% | Answers that changed between document versions |

**The 20% unanswerable slice is the one teams omit, and it is the most valuable.** Without it,
a system that fabricates an answer for every question can score above 0.85 overall. With it,
that system fails immediately. If you build only one slice deliberately, build this one.

## What each item contains

| Field | Required | Notes |
| --- | --- | --- |
| `id` | Yes | Stable across versions |
| `question` | Yes | Phrased as a user would, not as a librarian would |
| `ground_truth_passages` | Yes | Passage ids required to answer. Empty for unanswerable |
| `reference_answer` | For correctness | Expensive; skip if you are not measuring correctness |
| `answerable` | Yes | Drives the refusal metric |
| `slice` | Yes | Which composition slice above |
| `difficulty` | Recommended | Lets you report by difficulty instead of one flat average |
| `source` | Recommended | Production log, synthetic, or hand-written |
| `added` / `reviewed` | Yes | Dates. Items decay |

`ground_truth_passages` referencing passage ids rather than text is deliberate: it survives
re-chunking, which text does not. Change your chunk size and a text-based dataset silently
stops matching.

## Where questions come from

**Production logs — the best source.** Real questions, real phrasing, real distribution.
Sample across the whole distribution rather than the head, and include the questions that
produced complaints. Scrub personal data before the dataset leaves the production boundary.

**Domain experts — the best for hard cases.** Ask for questions a new employee gets wrong.
Those cluster exactly where your system will fail. Twenty questions from an expert are worth
two hundred generated ones.

**Synthetic generation — the best for volume, with a caveat.** Generating questions from
documents scales, but a model generating from a passage produces questions whose answer is
*in that passage*, phrased *like that passage*. Retrieval looks excellent and the number is
inflated. Use synthetic items for coverage and never as the majority of the set, and always
have a human review them.

**Adversarial — write these by hand.** Acronyms, near-duplicate entities, questions whose
answer changed last quarter, questions that look answerable and are not.

## The rules that keep the numbers honest

**Never tune on the evaluation set.** The moment you adjust chunking to fix an item, that item
measures your memory, not your system. Keep a separate development set for iteration and touch
the evaluation set only to measure.

**Freeze and version it.** A metric change is meaningless if the dataset moved too. Version
the dataset, record which version produced each result, and change it deliberately.

**Grow it from incidents.** Every production failure becomes a dataset item. This is the
highest-value maintenance you can do, and it makes the dataset converge on where your system
is actually weak rather than where you guessed it would be.

**Review it quarterly.** Documents change, and an item whose ground truth silently became
wrong reports a failure that is not real — or worse, a pass that is not real.

## Cost, honestly

For a 200-item dataset with reference answers, budget three to five days of a domain expert's
time, spread over a few weeks. That is the real cost and it is the reason this step gets
skipped.

The version without reference answers — questions, ground-truth passages, and the answerable
flag — costs perhaps a third of that, and still supports context recall, context precision,
faithfulness, and refusal accuracy. That is four of the five metrics that matter.

**Start there.** A 100-item dataset in use this month beats a 500-item dataset that never gets
finished.
