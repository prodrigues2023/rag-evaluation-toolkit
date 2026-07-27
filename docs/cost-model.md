# Cost reporting

[ADR-0003](./adr/0003-llm-as-judge.md) requires evaluation cost to be visible in every run —
"an evaluation whose cost is invisible is an evaluation that gets cancelled by surprise."
`Result.cost` (ADR-0005) carries `judgeCallCount` and `totalUsd` for exactly this reason.

## What actually costs money

| Component | Driver | Notes |
| --- | --- | --- |
| Judge calls | 1-2 calls per item per judge-scored metric (faithfulness, answer relevance) | Cached by `(item, systemVersion, judgePromptVersion, judgeModel, contentHash)` — an unchanged item costs nothing on rerun |
| Answer correctness (optional) | 1 extra call per item, only for items with `reference_answer` | Skipped entirely for datasets built without reference answers (golden-dataset.md) |
| Retrieval metrics | None | Context recall/precision/MRR/nDCG are arithmetic, no judge call (metrics.md) |

## Measured: the worked example (30 items)

Running `make eval` against the reference system (stub judge, no API key) reports
**36 judge calls on a cold cache, 0 on a warm rerun** — 24 answered items × up to 2 metrics
each (faithfulness + answer relevance), minus a few refused items that skip judging
entirely (no claims to check).

With a real judge (`ANTHROPIC_API_KEY` set), at illustrative small-model pricing
(~$1/MTok input, ~$5/MTok output — check current provider rates):

| Item | Tokens (rough) | Illustrative cost |
| --- | --- | --- |
| Faithfulness: claim extraction | ~150 in / ~60 out | ~$0.0005 |
| Faithfulness: per-claim judgment (avg ~1.5 claims) | ~250 in / ~40 out ×1.5 | ~$0.0007 |
| Answer relevance | ~100 in / ~30 out | ~$0.0003 |
| **Per answered item** | | **~$0.0015** |
| **30-item run (cold cache)** | | **~$0.045** |

## Projected monthly cost

The number that matters operationally is not the one-off run cost but the **cadence**:

| Cadence | Runs/month | Cost/month (cold-cache equivalent) |
| --- | --- | --- |
| Every PR (smoke suite, 20-30 items) | ~100 | ~$1.50-4.50 |
| Nightly regression gate (same 30-item set) | 30 | ~$1.35 |
| Release evaluation (500+ items, hypothetical) | ~2 | ~$1.50-3.00 |

Caching is what keeps this bounded: only items whose question, retrieved context, or answer
actually changed incur a fresh judge call (the [runner.py](../src/rageval/runner.py) cache-key
fix below is what makes that guarantee honest). A PR that touches unrelated code re-runs the
suite at near-zero judge cost.

## A real caching bug this repo's own build caught

[ADR-0003](./adr/0003-llm-as-judge.md) says to cache by `(item, system version, judge
version)`. The first implementation did exactly that — and a rerun after a retrieval-floor
code change (no version string bumped) reported **zero fresh judge calls**, serving cached
faithfulness scores for answers that had visibly changed. Fixed by folding a hash of the
actual `(question, context, answer)` content into the cache key: identical content still
cache-hits, but any content change forces a fresh judge call regardless of whether a human
remembered to bump `SYSTEM_VERSION`. Full detail in [ROADMAP.md](../ROADMAP.md#milestone-3--toolkit).
