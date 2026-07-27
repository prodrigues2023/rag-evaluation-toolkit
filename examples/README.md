# Worked example

A small, self-contained dataset demonstrating the contracts (ADR-0005) and
[golden-dataset.md](../docs/golden-dataset.md)'s composition guidance — not a production
evaluation set. 30 items over `corpus/passages.jsonl`'s 13 passages (4 policy documents plus
one deliberately superseded document for the temporal slice), covering every composition
slice at roughly the target proportions:

| Slice | Items | Target share | Actual |
| --- | --- | --- | --- |
| Straightforward factual | 9 | 30% | 30% |
| Multi-passage synthesis | 6 | 20% | 20% |
| Ambiguous / underspecified | 4 | 15% | 13% |
| Unanswerable | 6 | 20% | 20% |
| Adversarial phrasing | 4 | 10% | 13% |
| Temporal | 1 | 5% | 3% |

Every item validates against [dataset-item.json](../contracts/schemas/dataset-item.json).

## What each slice demonstrates here

- **Unanswerable (6 items):** none of the six have any content in the corpus — real gaps
  (parking, home-office expense, on-call pay, remote-work policy, bonus cap, parental leave
  stipend), not trick questions with a hidden answer.
- **Ambiguous (4 items):** `ground_truth_passages` lists *every* plausible passage the
  question could resolve to (e.g. "How much notice do I need?" → both the leave-notice and
  refund-window passages) — the correct system behavior is to ask which one, not silently
  pick one and guess.
- **Temporal (1 item):** `billing-refunds-v1:0` is a deliberately superseded passage (a 60-day
  refund window, replaced by the current 90-day one) kept in the corpus as a distractor —
  the item's ground truth is the *current* passage, and a system that retrieves the stale one
  instead fails silently unless this item is in the suite.
- **Adversarial phrasing (4 items):** misspellings, acronyms (`LOA`, `SOP`, `SLA`,
  `COBRA-equiv`), and terse phrasing over questions that otherwise map to straightforward
  factual items — testing whether retrieval degrades under real user phrasing, not just
  clean librarian-phrased queries.

## Using it

This is fixture data for exercising the toolkit once Milestone 3 ships a runner, and for
validating that an independent implementation of the contracts is interchangeable with this
one (ADR-0005's exit criterion). It is intentionally too small to be a real regression gate —
see [golden-dataset.md](../docs/golden-dataset.md)'s sizing table for what that requires.
