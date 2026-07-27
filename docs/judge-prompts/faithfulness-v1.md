# Judge prompt: faithfulness — v1

Versioned per ADR-0003 and ADR-0005: a prompt change is a new file (`faithfulness-v2.md`),
never an edit in place. `Result.provenance.judgePromptVersion` records which version produced
a given score.

## What this measures

[metrics.md](../metrics.md#faithfulness-groundedness): the fraction of atomic claims in the
answer that are entailed by the retrieved context. Decompose before scoring — a single
"rate this 1–5" call is the least reliable design ADR-0003 names, and this prompt is
structured specifically to avoid it.

## Inputs

- `question` — the original question
- `context` — the passages the system actually retrieved (not the ground truth)
- `answer` — the system's answer

## Step 1 — claim extraction

```
Decompose the following answer into a list of atomic factual claims. An atomic claim
asserts exactly one fact and cannot be split further without losing meaning. Ignore
hedges, greetings, and meta-commentary ("I found that...") -- extract only the
substantive claims.

Question: {question}
Answer: {answer}

Respond as a JSON array of strings, one claim per element.
```

## Step 2 — per-claim entailment judgment

Run once per extracted claim:

```
You are judging whether a claim is supported by a set of context passages. A claim is
"entailed" only if the context passages directly support it -- not if it merely does
not contradict it, and not if it requires outside knowledge to connect the dots.

Context passages:
{context}

Claim: {claim}

Respond as JSON: {"entailed": true|false, "reason": "<one sentence citing which passage
supports or fails to support this claim>"}
```

## Aggregation

`faithfulness = (entailed claims) / (total claims)`. An answer with zero extracted claims
(e.g. a pure refusal) is not scored by this metric — refusal correctness
([refusal-accuracy scoring](#) is not judge-based; see ADR-0002) covers that case instead.

## Determinism

Temperature 0, fixed seed where the judge model supports it. Report the score variance
across three repeated runs of the smoke suite (ADR-0003) — a change smaller than that
variance is noise, not a regression.

## Calibration status

Not yet calibrated against human labels (Milestone 4). Treat scores from this prompt as
directional until the agreement study runs and reports Cohen's kappa.
