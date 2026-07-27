"""Retrieval metrics (docs/metrics.md) -- none require a judge. All return
`None` when `ground_truth_passages` is empty (the unanswerable slice): these
metrics measure whether the *right* passages were found, and there is no
"right passage" to find for a question with none -- scoring it 0 would
punish a system for correctly having nothing to retrieve, and scoring it 1
would claim a success that was never attempted. `None` means "not
applicable", excluded from aggregation rather than averaged in either
direction.
"""
import math


def context_recall(retrieved: list[str], ground_truth: list[str]) -> float | None:
    if not ground_truth:
        return None
    hits = len(set(retrieved) & set(ground_truth))
    return hits / len(ground_truth)


def context_precision(retrieved: list[str], ground_truth: list[str]) -> float | None:
    """Average precision: precision@k at each rank where a relevant item
    was found, summed and divided by the total number of relevant items --
    a relevant item ranked higher contributes more, and a relevant item
    never retrieved at all still counts in the denominator (contributing
    zero), so precision cannot be inflated by ignoring a miss."""
    if not ground_truth:
        return None
    truth_set = set(ground_truth)

    hits = 0
    precisions = []
    for i, item in enumerate(retrieved, start=1):
        if item in truth_set:
            hits += 1
            precisions.append(hits / i)
    return sum(precisions) / len(truth_set)


def mrr(retrieved: list[str], ground_truth: list[str]) -> float | None:
    if not ground_truth:
        return None
    truth_set = set(ground_truth)
    for i, item in enumerate(retrieved, start=1):
        if item in truth_set:
            return 1.0 / i
    return 0.0


def ndcg(retrieved: list[str], ground_truth: list[str]) -> float | None:
    if not ground_truth:
        return None
    truth_set = set(ground_truth)

    def dcg(items: list[str]) -> float:
        return sum(
            (1.0 if item in truth_set else 0.0) / math.log2(i + 2)
            for i, item in enumerate(items)
        )

    actual = dcg(retrieved)
    ideal_order = list(truth_set) + [r for r in retrieved if r not in truth_set]
    ideal = dcg(ideal_order[: max(len(retrieved), len(truth_set))])
    if ideal == 0:
        return 0.0
    return actual / ideal
