from rageval.metrics_retrieval import context_precision, context_recall, mrr, ndcg


def test_context_recall_full_hit():
    assert context_recall(["a", "b"], ["a", "b"]) == 1.0


def test_context_recall_partial_hit():
    assert context_recall(["a"], ["a", "b"]) == 0.5


def test_context_recall_none_for_unanswerable():
    assert context_recall(["a", "b"], []) is None


def test_mrr_first_position():
    assert mrr(["a", "b"], ["a"]) == 1.0


def test_mrr_second_position():
    assert mrr(["x", "a"], ["a"]) == 0.5


def test_mrr_zero_when_not_found():
    assert mrr(["x", "y"], ["a"]) == 0.0


def test_context_precision_rewards_earlier_rank():
    high = context_precision(["a", "x", "y"], ["a"])
    low = context_precision(["x", "y", "a"], ["a"])
    assert high > low


def test_context_precision_penalises_missed_relevant_item():
    partial = context_precision(["a"], ["a", "b"])
    full = context_precision(["a", "b"], ["a", "b"])
    assert partial < full


def test_ndcg_perfect_order_is_one():
    assert ndcg(["a", "b"], ["a", "b"]) == 1.0


def test_ndcg_relevant_item_ranked_first_scores_higher():
    high = ndcg(["a", "x"], ["a"])
    low = ndcg(["x", "a"], ["a"])
    assert high > low
