from rageval.judge import judge_answer_relevance, judge_faithfulness


def test_faithfulness_perfect_when_claim_is_literal_substring():
    result = judge_faithfulness(
        "how much notice", ["Employees must give 30 days notice. Other text."], "Employees must give 30 days notice. [1]"
    )
    assert result.score == 1.0


def test_faithfulness_zero_when_claim_not_in_any_context():
    result = judge_faithfulness("q", ["completely unrelated text"], "A fabricated claim not present. [1]")
    assert result.score == 0.0


def test_faithfulness_has_a_reason_per_claim():
    result = judge_faithfulness("q", ["Fact A is true."], "Fact A is true. [1]")
    assert len(result.reasons) == 1


def test_answer_relevance_high_for_overlapping_terms():
    result = judge_answer_relevance("what is the notice period", "The notice period is 30 days.")
    assert result.score > 0.5


def test_answer_relevance_low_for_unrelated_answer():
    result = judge_answer_relevance("what is the notice period", "Bananas are yellow fruit.")
    assert result.score < 0.5
