import json

import pytest

from rageval.reference_system import ReferenceSystem


@pytest.fixture
def corpus_path(tmp_path):
    path = tmp_path / "passages.jsonl"
    rows = [
        {"id": "p1", "documentId": "d1", "text": "Employees must give 30 days notice before leave."},
        {"id": "p2", "documentId": "d1", "text": "Refunds are available within 90 days of purchase."},
    ]
    path.write_text("\n".join(json.dumps(r) for r in rows))
    return str(path)


def test_answers_a_matching_question(corpus_path):
    system = ReferenceSystem(corpus_path)
    response = system.answer("q1", "How much notice before leave?")
    assert response.refused is False
    assert "p1" in response.retrievedPassageIds
    assert response.citedPassageIds == ["p1"]


def test_refuses_an_unrelated_question(corpus_path):
    system = ReferenceSystem(corpus_path)
    response = system.answer("q2", "What is the weather forecast for tomorrow?")
    assert response.refused is True
    assert response.answer is None


def test_answer_cites_with_a_marker(corpus_path):
    system = ReferenceSystem(corpus_path)
    response = system.answer("q3", "refunds purchase")
    assert response.answer.endswith("[1]")
