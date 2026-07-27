# Judge prompt: answer correctness — v1

## What this measures

[metrics.md](../metrics.md#answer-correctness): agreement with a reference answer. Requires
`DatasetItem.reference_answer` — the expensive field
([golden-dataset.md](../golden-dataset.md)) — so this judge only runs on items that have one.
Skip this metric entirely for a dataset built without reference answers; it is not one of the
four metrics [golden-dataset.md](../golden-dataset.md) names as achievable from ground-truth
passages and the answerable flag alone.

## Inputs

- `question`
- `reference_answer`
- `answer` (the system's answer)

## Prompt

```
Compare the candidate answer to the reference answer for the same question. Judge
whether they agree on the substantive facts -- not whether the wording matches.
A candidate phrased completely differently from the reference, but asserting the same
facts, is correct. A candidate that omits a material fact the reference states, or
asserts something the reference contradicts, is not.

Question: {question}
Reference answer: {reference_answer}
Candidate answer: {answer}

Respond as JSON: {"score": <float 0.0-1.0>, "reason": "<one sentence naming the
specific agreement or disagreement>"}
```

## Known caveat (from metrics.md, restated here because it changes how to read this
## judge's output)

This is expected to be the noisiest metric in the suite. It penalises correct answers
phrased differently from the reference more than any other metric here, because "agree on
substantive facts" is a judgment call the model itself makes inconsistently between runs.
**Treat this as a trend indicator, not a gate** — do not threshold a release on this metric
alone.

## Aggregation

Reported per item, only for items where `reference_answer` is non-null. Items without one
are excluded from this metric's per-slice aggregate, not scored as zero.

## Calibration status

Not yet calibrated (Milestone 4) — and expect the lowest kappa of the three judge-scored
metrics here, per the caveat above.
