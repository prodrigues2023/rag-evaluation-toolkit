"""Generation metrics that need no judge -- refusal accuracy and citation
validity are both mechanical (docs/metrics.md). Faithfulness and answer
relevance need a judge; see judge.py.
"""
from .schemas import DatasetItem, SystemResponse


def refusal_correct(item: DatasetItem, response: SystemResponse) -> bool:
    """True if the system refused exactly when it should have -- the
    metric that keeps faithfulness honest (ADR-0002): a system that refuses
    everything scores perfectly on faithfulness and fails here instead."""
    should_refuse = not item.answerable
    return should_refuse == response.refused


def citation_validity(response: SystemResponse) -> float | None:
    """Mechanical: does every cited passage id actually appear among what
    was retrieved? None when the system refused (nothing to cite); 0.0 for
    an answered question with no citations at all (an uncited answer is
    the failure this metric exists to catch, not a metric that doesn't
    apply)."""
    if response.refused:
        return None
    if not response.citedPassageIds:
        return 0.0
    retrieved = set(response.retrievedPassageIds)
    valid = sum(1 for cid in response.citedPassageIds if cid in retrieved)
    return valid / len(response.citedPassageIds)
