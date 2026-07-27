"""The evaluation runner (Milestone 3): dataset in, `Result` out, with a
judge cache so re-running an unchanged suite costs nothing extra (ADR-0003).
"""
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

from . import metrics_generation, metrics_retrieval
from .config import (
    CORPUS_PATH,
    GOLDEN_SET_PATH,
    JUDGE_PROMPT_VERSION_ANSWER_RELEVANCE,
    JUDGE_PROMPT_VERSION_FAITHFULNESS,
    RUN_DIR,
    SYSTEM_VERSION,
)
from .dataset import load_dataset, read_jsonl
from .judge import current_judge_model, judge_answer_relevance, judge_faithfulness
from .reference_system import ReferenceSystem
from .schemas import Cost, ItemResult, Provenance, Result, SliceAggregate


class JudgeCache:
    def __init__(self, path: Path):
        self.path = path
        self.data = json.loads(path.read_text()) if path.exists() else {}
        self.misses = 0

    def get_or_compute(self, key: str, compute):
        if key in self.data:
            return self.data[key]
        self.misses += 1
        result = compute()
        self.data[key] = result
        return result

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2))


def _cache_key(*parts: str) -> str:
    """ADR-0003 says cache by (item, system version, judge version) --
    followed literally at first, this caught a real staleness bug during
    verification: `systemVersion` is a hand-maintained constant that does
    not bump itself when the reference system's actual behavior changes
    (e.g. a retrieval-floor tweak that changes which passage gets
    retrieved), so a rerun after a code change silently served cached
    faithfulness/relevance scores for a *different* answer than the one
    just produced -- zero judge calls made, on a run where the underlying
    content had visibly changed. Fixed by folding a hash of the actual
    (question, context, answer) content into the key: identical content
    still cache-hits (ADR-0003's cost goal intact), but any content change
    forces a fresh judge call whether or not someone remembered to bump a
    version string.
    """
    return "|".join(parts)


def run_evaluation(
    dataset_path: str = GOLDEN_SET_PATH,
    corpus_path: str = CORPUS_PATH,
    run_dir: str = RUN_DIR,
) -> Result:
    started_at = datetime.now(timezone.utc)
    items = load_dataset(dataset_path)
    passages_by_id = {p["id"]: p["text"] for p in read_jsonl(corpus_path)}
    system = ReferenceSystem(corpus_path)
    judge_model = current_judge_model()

    cache = JudgeCache(Path(run_dir) / "judge_cache.json")
    item_results: list[ItemResult] = []

    for item in items:
        response = system.answer(item.id, item.question)

        context_recall = metrics_retrieval.context_recall(response.retrievedPassageIds, item.ground_truth_passages)
        context_precision = metrics_retrieval.context_precision(response.retrievedPassageIds, item.ground_truth_passages)
        mrr = metrics_retrieval.mrr(response.retrievedPassageIds, item.ground_truth_passages)
        ndcg = metrics_retrieval.ndcg(response.retrievedPassageIds, item.ground_truth_passages)
        refusal_correct = metrics_generation.refusal_correct(item, response)
        citation_validity = metrics_generation.citation_validity(response)

        faithfulness = answer_relevance = None
        judge_reasons: dict[str, list[str]] = {}

        if not response.refused and response.answer:
            context_texts = [passages_by_id[pid] for pid in response.retrievedPassageIds if pid in passages_by_id]
            content_hash = hashlib.sha256(
                (item.question + "|" + "|".join(context_texts) + "|" + response.answer).encode("utf-8")
            ).hexdigest()[:16]

            def _compute_faithfulness():
                r = judge_faithfulness(item.question, context_texts, response.answer)
                return {"score": r.score, "reasons": r.reasons}

            def _compute_relevance():
                r = judge_answer_relevance(item.question, response.answer)
                return {"score": r.score, "reasons": r.reasons}

            faithfulness_key = _cache_key(item.id, SYSTEM_VERSION, JUDGE_PROMPT_VERSION_FAITHFULNESS, judge_model, content_hash)
            faithfulness_cached = cache.get_or_compute(faithfulness_key, _compute_faithfulness)
            faithfulness = faithfulness_cached["score"]
            judge_reasons["faithfulness"] = faithfulness_cached["reasons"]

            relevance_key = _cache_key(item.id, SYSTEM_VERSION, JUDGE_PROMPT_VERSION_ANSWER_RELEVANCE, judge_model, content_hash)
            relevance_cached = cache.get_or_compute(relevance_key, _compute_relevance)
            answer_relevance = relevance_cached["score"]
            judge_reasons["answerRelevance"] = relevance_cached["reasons"]

        item_results.append(
            ItemResult(
                questionId=item.id,
                slice=item.slice,
                contextRecall=context_recall,
                contextPrecision=context_precision,
                mrr=mrr,
                ndcg=ndcg,
                faithfulness=faithfulness,
                answerRelevance=answer_relevance,
                answerCorrectness=None,
                refusalCorrect=refusal_correct,
                citationValidity=citation_validity,
                latencyMs=response.latencyMs,
                costUsd=response.costUsd,
                judgeReasons=judge_reasons,
            )
        )

    cache.save()

    per_slice = _aggregate_by_slice(item_results)
    overall = _aggregate_overall(item_results)
    completed_at = datetime.now(timezone.utc)

    return Result(
        runId=f"run-{int(time.time())}",
        provenance=Provenance(
            datasetId=Path(dataset_path).stem,
            datasetVersion="1.0.0",
            systemVersion=SYSTEM_VERSION,
            judgeModel=judge_model,
            judgePromptVersion=JUDGE_PROMPT_VERSION_FAITHFULNESS,
            startedAt=started_at.isoformat(),
            completedAt=completed_at.isoformat(),
        ),
        items=item_results,
        perSlice=per_slice,
        overallByMetric=overall,
        cost=Cost(totalUsd=0.0, judgeCallCount=cache.misses),
    )


def _avg(values: list[float]) -> float | None:
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def _aggregate_by_slice(items: list[ItemResult]) -> dict[str, SliceAggregate]:
    by_slice: dict[str, list[ItemResult]] = {}
    for item in items:
        by_slice.setdefault(item.slice, []).append(item)

    result = {}
    for slice_name, slice_items in by_slice.items():
        refusal_values = [i.refusalCorrect for i in slice_items if i.refusalCorrect is not None]
        result[slice_name] = SliceAggregate(
            itemCount=len(slice_items),
            contextRecall=_avg([i.contextRecall for i in slice_items]),
            faithfulness=_avg([i.faithfulness for i in slice_items]),
            refusalAccuracy=(sum(refusal_values) / len(refusal_values)) if refusal_values else None,
        )
    return result


def _aggregate_overall(items: list[ItemResult]) -> dict[str, float]:
    metrics = {}
    for field_name in ("contextRecall", "contextPrecision", "mrr", "ndcg", "faithfulness", "answerRelevance", "citationValidity"):
        avg = _avg([getattr(i, field_name) for i in items])
        if avg is not None:
            metrics[field_name] = avg
    refusal_values = [i.refusalCorrect for i in items if i.refusalCorrect is not None]
    if refusal_values:
        metrics["refusalAccuracy"] = sum(refusal_values) / len(refusal_values)
    return metrics


if __name__ == "__main__":
    from .gate import print_report

    print_report(run_evaluation())
