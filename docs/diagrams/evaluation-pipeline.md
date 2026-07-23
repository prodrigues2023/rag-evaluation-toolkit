# Evaluation pipeline

## The run

```mermaid
graph TB
    ds[("Golden dataset<br/><i>versioned</i>")]
    sys["System under test<br/><i>pinned version</i>"]
    runner["Evaluation runner"]
    cache[("Judge cache<br/><i>keyed by item +<br/>system + judge version</i>")]
    judge["Judge model<br/><i>pinned version</i>"]
    ret["Retrieval metrics<br/><i>computed, no judge</i>"]
    gen["Generation metrics<br/><i>judge required</i>"]
    report["Report<br/><i>per slice, with<br/>versions and cost</i>"]
    gate{"Gate"}

    ds --> runner
    runner -->|"question"| sys
    sys -->|"retrieved passages<br/>+ answer"| runner
    runner --> ret
    runner --> gen
    gen <-->|"lookup / store"| cache
    gen -->|"on cache miss"| judge
    ret --> report
    gen --> report
    report --> gate
    gate -->|"core metrics pass"| pass["Merge / release"]
    gate -->|"any core metric fails"| fail["Block, with the<br/>failing slice named"]

    classDef data fill:#438dd5,stroke:#2e6295,color:#fff
    classDef proc fill:#2d6a4f,stroke:#1b4332,color:#fff
    classDef judgecls fill:#7b4b94,stroke:#553367,color:#fff
    classDef good fill:#2d6a4f,stroke:#1b4332,color:#fff
    classDef bad fill:#c8553d,stroke:#8f3c2b,color:#fff

    class ds,cache,report data
    class runner,ret,gen,sys proc
    class judge judgecls
    class pass good
    class fail bad
```

**Retrieval metrics need no judge.** Context recall and precision are set operations against
labelled passage ids — cheap, deterministic, and fast. Running them first means a retrieval
regression is caught before a single judge call is spent, which matters both for cost and for
diagnosis.

**The judge cache is keyed by all three versions.** Re-running an unchanged suite costs almost
nothing; changing any of the dataset, the system, or the judge invalidates exactly the entries
that need recomputing. Without the judge version in the key, a judge upgrade silently reuses
old scores and the resulting comparison is invalid.

**The gate names the failing slice.** "Faithfulness 0.87, below 0.90" sends someone hunting.
"Faithfulness 0.87 on the multi-passage slice; 0.94 elsewhere" points at the fix.

---

## Where it runs

```mermaid
graph LR
    pr["Pull request"] -->|"smoke suite<br/>20-30 items<br/>< 2 min"| pr_gate["Blocks merge on<br/>core metric failure"]
    nightly["Nightly"] -->|"full suite<br/>150-300 items"| trend["Trend dashboard<br/>+ alert on drop"]
    release["Release candidate"] -->|"full suite<br/>+ human sample<br/>10-20 items"| signoff["Sign-off record"]
    prod["Production"] -->|"sampled live traffic<br/>faithfulness only"| drift["Drift monitor"]

    classDef trigger fill:#438dd5,stroke:#2e6295,color:#fff
    classDef out fill:#2d6a4f,stroke:#1b4332,color:#fff
    class pr,nightly,release,prod trigger
    class pr_gate,trend,signoff,drift out
```

Four cadences, because one does not fit. A suite slow enough to be thorough will not run on
every pull request, and a suite fast enough for a pull request is not thorough enough to
release on.

**Production drift monitoring is the one teams skip**, and it is where the real failures
appear. The golden dataset is a sample of *anticipated* questions; real questions drift away
from it continuously as users learn what the system does and as the corpus changes. Sampling
live traffic for faithfulness — no ground truth needed, since faithfulness is measured against
the retrieved context rather than a reference answer — catches degradation the offline suite
cannot see.

---

## What a result must carry

A score without its provenance is not comparable to anything:

| Field | Why |
| --- | --- |
| Dataset version | A score against a different dataset is a different measurement |
| System version | Which commit, which prompt version, which model |
| Judge model and prompt version | A judge change moves every score with no system change |
| Per-slice breakdown | The aggregate hides the slice that matters |
| Run cost and duration | Evaluation nobody budgets for gets cancelled |
| Variance across runs | Distinguishes a real regression from judge noise |

The last one is the one most often missing. Without a known noise floor, every small movement
looks like a signal, and teams chase changes that were never real.
