from rageval.metrics_generation import citation_validity, refusal_correct
from rageval.schemas import DatasetItem, SystemResponse


def _item(answerable: bool) -> DatasetItem:
    return DatasetItem(
        id="i1", question="q", ground_truth_passages=[], answerable=answerable,
        slice="unanswerable", added="2026-01-01", reviewed="2026-01-01",
    )


def _response(refused: bool, cited=None, retrieved=None) -> SystemResponse:
    return SystemResponse(
        questionId="i1", retrievedPassageIds=retrieved or [], answer=None if refused else "a",
        refused=refused, citedPassageIds=cited or [], latencyMs=1.0,
    )


def test_refusal_correct_when_should_refuse_and_did():
    assert refusal_correct(_item(answerable=False), _response(refused=True)) is True


def test_refusal_incorrect_when_should_refuse_but_answered():
    assert refusal_correct(_item(answerable=False), _response(refused=False)) is False


def test_refusal_correct_when_answerable_and_answered():
    assert refusal_correct(_item(answerable=True), _response(refused=False)) is True


def test_citation_validity_none_when_refused():
    assert citation_validity(_response(refused=True)) is None


def test_citation_validity_zero_when_no_citations():
    assert citation_validity(_response(refused=False, cited=[])) == 0.0


def test_citation_validity_full_when_all_cited_were_retrieved():
    r = _response(refused=False, cited=["p1"], retrieved=["p1", "p2"])
    assert citation_validity(r) == 1.0


def test_citation_validity_partial_when_some_cited_not_retrieved():
    r = _response(refused=False, cited=["p1", "p3"], retrieved=["p1", "p2"])
    assert citation_validity(r) == 0.5
