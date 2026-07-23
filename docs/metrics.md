# Metrics reference

Every metric below states what it detects, what it does **not** detect, and what a realistic
target looks like. A metric you cannot act on is a number on a dashboard, not a measurement.

## The split that matters

A RAG pipeline has two halves that fail for different reasons and are fixed in different
places.

```mermaid
graph LR
    q["Question"] --> r["Retrieval"]
    r --> c["Retrieved context"]
    c --> g["Generation"]
    g --> a["Answer"]

    r -.->|"context recall<br/>context precision<br/>MRR / nDCG"| m1["Retrieval metrics<br/><i>fix: chunking, embeddings,<br/>hybrid search, re-ranking</i>"]
    g -.->|"faithfulness<br/>answer relevance<br/>refusal accuracy"| m2["Generation metrics<br/><i>fix: prompt, model,<br/>context ordering</i>"]

    classDef flow fill:#438dd5,stroke:#2e6295,color:#fff
    classDef metric fill:#2d6a4f,stroke:#1b4332,color:#fff
    class q,r,c,g,a flow
    class m1,m2 metric
```

**Diagnose retrieval first.** If the right passage was never retrieved, no amount of prompt
engineering will produce a correct answer, and every hour spent on the prompt is wasted. The
most common failure in RAG debugging is tuning the generation half of a retrieval problem.

---

## Retrieval metrics

### Context recall

**Detects:** whether the passages needed to answer were retrieved at all.
**Definition:** of the ground-truth passages required to answer, the fraction that appear in
the retrieved set.
**Target:** > 0.90. This is the ceiling on everything downstream — a passage that was not
retrieved cannot be used, and no other metric can recover from it.
**Does not detect:** whether the retrieved set is full of irrelevant material as well.

Measure at your actual `k`, not at `k=100`. Recall@100 is easy and meaningless if you pass
five chunks to the model.

### Context precision

**Detects:** whether relevant passages rank *above* irrelevant ones.
**Definition:** a rank-weighted measure of relevant items in the retrieved set — relevant
passages at position 1 count for more than at position 5.
**Target:** > 0.80.
**Why it matters beyond recall:** models attend unevenly across a long context. A relevant
passage buried under four irrelevant ones is frequently ignored, so precision failures show
up as generation failures.

### MRR and nDCG

**Detects:** ranking quality in general.
**Use when:** comparing retrieval configurations against each other — different embedding
models, chunk sizes, fusion strategies.
**Do not use for:** go/no-go thresholds. They are excellent comparative metrics and poor
absolute ones; "nDCG is 0.71" answers no operational question.

### Retrieval latency

**Detects:** the part of the latency budget you can actually control.
**Target:** set from your budget. Measure the stages separately — embedding, search,
re-ranking — because the fix differs entirely by stage.

---

## Generation metrics

### Faithfulness (groundedness)

**Detects:** claims in the answer that are not supported by the retrieved context. This is the
hallucination metric, and it is the most important number in the suite.
**Definition:** decompose the answer into atomic claims; the score is the fraction entailed by
the context.
**Target:** > 0.90 for internal tools, > 0.95 where answers inform decisions about people.
**Does not detect:** whether the answer is *correct*. An answer faithfully grounded in an
outdated document is faithful and wrong. Faithfulness measures the model's honesty about its
sources, not the quality of the sources.

That distinction is the one most teams miss. High faithfulness with a stale corpus is a system
that reliably tells you last year's policy.

### Answer relevance

**Detects:** answers that are grounded and true but do not address the question — a common
failure when retrieval returns adjacent material.
**Definition:** semantic alignment between the question and the answer.
**Target:** > 0.85.
**Does not detect:** factual errors. A fluent, on-topic, wrong answer scores well.

### Answer correctness

**Detects:** agreement with a reference answer.
**Target:** > 0.80, and expect this to be your noisiest metric.
**Caveat:** it requires reference answers, which is the expensive part of dataset
construction, and it penalises correct answers phrased differently from the reference. Useful
as a trend, dangerous as a gate.

### Refusal accuracy

**Detects:** whether the system declines when it should, and only when it should. Measured on
two dedicated slices: unanswerable questions, and answerable ones.
**Target:** > 0.95 correct refusal on unanswerable questions; < 0.05 incorrect refusal on
answerable ones.
**Why it deserves its own metric:** a system optimised only for faithfulness learns to refuse
constantly, and scores beautifully while being useless. This is the metric that catches that,
and almost nobody measures it.

---

## Operational metrics

| Metric | Why | Target |
| --- | --- | --- |
| Cost per query | Governs whether the system survives budget review | Set from the business case |
| Tokens per query | Where cost actually comes from; usually context size | Track p50 and p95 |
| End-to-end latency | User experience | From the latency budget |
| Citation validity | Broken or fabricated citations destroy trust faster than wrong answers | > 0.99 |

Citation validity is mechanical — does the cited passage exist and does it contain the
supporting text — so it is cheap to compute and worth gating on.

---

## What none of these measure

Stated plainly, because a green dashboard invites false confidence:

- **Whether the corpus is any good.** Contradictory, outdated, or missing documents produce
  low-quality answers that every metric here rates as excellent.
- **Whether users are satisfied.** Metric agreement with human preference is real but partial.
  Keep a human review loop; see [ADR-0003](./adr/0003-llm-as-judge.md).
- **Performance on questions nobody thought to ask.** The dataset is a sample of anticipated
  use. Production questions drift away from it continuously — see
  [golden-dataset.md](./golden-dataset.md).
- **Harm.** Safety, bias, and misuse need their own evaluation, not a threshold on this table.

## Choosing a starting set

Measuring everything on day one guarantees measuring nothing well. Start with four:

1. **Context recall** — the ceiling on everything else
2. **Faithfulness** — the failure users notice and remember
3. **Refusal accuracy** — the metric that keeps faithfulness honest
4. **Cost per query** — the metric that decides whether the project continues

Add the rest when one of these fails and you need to know why.
