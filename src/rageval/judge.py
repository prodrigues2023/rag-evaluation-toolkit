"""The LLM judge (ADR-0003): a **stub judge** by default (deterministic,
offline, no API key), and a real Claude judge when `ANTHROPIC_API_KEY` is
set -- same fallback pattern as rag-reference-architecture's generator.

The stub is not a general entailment checker. It works *because* the
reference system's answers are extractive (reference_system.py): a claim
is exactly a literal sentence from a retrieved passage, so "is this claim
entailed by the context" is exactly decidable as a substring check. A real
system with an LLM-generated answer needs the real judge -- the stub would
silently score every paraphrased claim as unfaithful, which is why it is
disclosed here rather than left to be discovered as a false regression.
"""
import json
import re
from dataclasses import dataclass, field

import httpx

from .config import ANTHROPIC_API_KEY, JUDGE_MODEL_REAL, JUDGE_MODEL_STUB

_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
_TOKEN_RE = re.compile(r"[a-z0-9]+")
_CITATION_MARKER_RE = re.compile(r"\s*\[\d+\]\s*$")


@dataclass
class JudgeResult:
    score: float
    reasons: list[str] = field(default_factory=list)


def current_judge_model() -> str:
    return JUDGE_MODEL_REAL if ANTHROPIC_API_KEY else JUDGE_MODEL_STUB


def _stub_faithfulness(question: str, context_texts: list[str], answer: str) -> JudgeResult:
    claims = [c.strip() for c in _SENTENCE_RE.split(_CITATION_MARKER_RE.sub("", answer)) if c.strip()]
    if not claims:
        return JudgeResult(score=1.0, reasons=["no claims to check (empty answer)"])

    entailed = 0
    reasons = []
    for claim in claims:
        found = any(claim in text for text in context_texts)
        entailed += found
        reasons.append(f"{'entailed' if found else 'NOT entailed'}: \"{claim[:80]}\"")
    return JudgeResult(score=entailed / len(claims), reasons=reasons)


def _stub_answer_relevance(question: str, answer: str) -> JudgeResult:
    q_tokens = set(_TOKEN_RE.findall(question.lower()))
    a_tokens = set(_TOKEN_RE.findall(answer.lower()))
    if not q_tokens:
        return JudgeResult(score=1.0, reasons=["empty question"])
    overlap = len(q_tokens & a_tokens) / len(q_tokens)
    return JudgeResult(score=overlap, reasons=[f"token overlap with question: {overlap:.2f}"])


def _call_claude(system_prompt: str, user_message: str) -> dict:
    if not ANTHROPIC_API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY is not set")
    response = httpx.post(
        "https://api.anthropic.com/v1/messages",
        headers={
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": JUDGE_MODEL_REAL,
            "max_tokens": 500,
            "temperature": 0,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_message}],
        },
        timeout=30,
    )
    response.raise_for_status()
    text_out = "".join(b["text"] for b in response.json()["content"] if b["type"] == "text")
    return json.loads(text_out)


def _real_faithfulness(question: str, context_texts: list[str], answer: str) -> JudgeResult:
    claims_raw = _call_claude(
        "Decompose the answer into atomic factual claims, ignoring hedges and meta-commentary. "
        "Respond as a JSON array of strings.",
        f"Question: {question}\nAnswer: {answer}",
    )
    context = "\n\n".join(context_texts)
    entailed = 0
    reasons = []
    for claim in claims_raw:
        verdict = _call_claude(
            "Judge whether a claim is entailed by the context passages. Respond as JSON: "
            '{"entailed": true|false, "reason": "..."}',
            f"Context:\n{context}\n\nClaim: {claim}",
        )
        entailed += bool(verdict.get("entailed"))
        reasons.append(verdict.get("reason", ""))
    if not claims_raw:
        return JudgeResult(score=1.0, reasons=["no claims to check"])
    return JudgeResult(score=entailed / len(claims_raw), reasons=reasons)


def _real_answer_relevance(question: str, answer: str) -> JudgeResult:
    verdict = _call_claude(
        "Judge whether the answer directly addresses the question, as semantic alignment, "
        'not correctness. Respond as JSON: {"score": <float 0-1>, "reason": "..."}',
        f"Question: {question}\nAnswer: {answer}",
    )
    return JudgeResult(score=float(verdict.get("score", 0.0)), reasons=[verdict.get("reason", "")])


def judge_faithfulness(question: str, context_texts: list[str], answer: str) -> JudgeResult:
    if ANTHROPIC_API_KEY:
        return _real_faithfulness(question, context_texts, answer)
    return _stub_faithfulness(question, context_texts, answer)


def judge_answer_relevance(question: str, answer: str) -> JudgeResult:
    if ANTHROPIC_API_KEY:
        return _real_answer_relevance(question, answer)
    return _stub_answer_relevance(question, answer)
