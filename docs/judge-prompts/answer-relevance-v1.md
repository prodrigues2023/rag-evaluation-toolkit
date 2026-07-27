# Judge prompt: answer relevance — v1

## What this measures

[metrics.md](../metrics.md#answer-relevance): whether the answer actually addresses the
question asked — distinct from faithfulness, which only checks whether claims are grounded.
A grounded, true, off-topic answer scores well on faithfulness and poorly here.

## Inputs

- `question`
- `answer`

Context is deliberately **not** an input to this judgment — relevance is about the
question/answer relationship, not the answer/context relationship (that's faithfulness).
Including context here is a common mistake that conflates the two metrics.

## Prompt

```
Judge whether the following answer directly addresses the question asked, on a scale
that reflects semantic alignment -- not correctness, not grounding, only whether the
answer is actually about what was asked.

A relevant answer addresses the question even if brief. An irrelevant answer talks
around the topic, answers a different but related question, or pads with tangential
information without addressing the actual question.

Question: {question}
Answer: {answer}

Respond as JSON: {"score": <float 0.0-1.0>, "reason": "<one sentence>"}
```

## Aggregation

Reported directly per item (no claim decomposition needed — relevance is a property of
the whole answer, not individual claims). Averaged per slice per ADR-0002's reporting rules.

## Known failure mode

A verbose answer that restates the question before wandering off-topic can score higher
than a terse, correct one — position/verbosity bias (ADR-0003). Watch for this specifically
during calibration (Milestone 4); it is the bias this metric is most exposed to.

## Calibration status

Not yet calibrated (Milestone 4).
