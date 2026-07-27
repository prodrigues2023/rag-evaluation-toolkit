"""A minimal reference system under test -- so the toolkit has something to
evaluate on day one (Milestone 3's exit criterion: evaluate the sample
system against the sample dataset in under five minutes). It is a stub RAG
pipeline (hashed-embedding retrieval + extractive generation, the same
techniques disclosed across the portfolio's other reference
implementations), not a system anyone should judge the *methodology*
against -- the point is that `SystemResponse` is all any real system needs
to expose to be evaluated instead.
"""
import hashlib
import math
import re
import time
from dataclasses import dataclass

from .config import CORPUS_PATH, TOP_K
from .dataset import read_jsonl
from .schemas import SystemResponse

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")
_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "did", "do",
    "does", "for", "from", "had", "has", "have", "how", "i", "if", "in",
    "is", "it", "its", "of", "on", "or", "that", "the", "their", "there",
    "these", "this", "to", "was", "we", "were", "what", "when", "where",
    "which", "who", "why", "will", "with", "you", "your",
}
_EMBEDDING_DIM = 128
# A floor of 1 shared token turned out to be no floor at all: caught during
# evaluation (Milestone 4), "What is the on-call compensation rate?" shared
# only the single generic word "rate" with an HR passage, and "What is the
# maximum bonus an engineer can earn?" shared only "engineer" with a
# security passage -- both answered confidently from unrelated content
# instead of refusing. Raised to require genuine multi-word overlap.
_LEXICAL_FLOOR = 2
_SEMANTIC_FLOOR = 0.45


def _tokens(text: str) -> set[str]:
    # Single-character tokens are almost always contraction debris
    # ("company's" -> "company", "s") rather than real content words, and
    # were inflating lexical-overlap counts -- excluded, not stopworded,
    # since they are noise rather than common words.
    return {
        t for t in _TOKEN_RE.findall(text.lower())
        if t not in _STOPWORDS and len(t) > 1
    }


def _embed(text: str) -> list[float]:
    vector = [0.0] * _EMBEDDING_DIM
    for token in _TOKEN_RE.findall(text.lower()):
        digest = hashlib.md5(token.encode("utf-8")).digest()
        bucket = int.from_bytes(digest[:4], "big") % _EMBEDDING_DIM
        sign = 1.0 if digest[4] % 2 == 0 else -1.0
        vector[bucket] += sign
    norm = math.sqrt(sum(v * v for v in vector))
    return [v / norm for v in vector] if norm else vector


def _cosine(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


@dataclass
class Passage:
    id: str
    document_id: str
    text: str
    tokens: set[str]
    vector: list[float]


class ReferenceSystem:
    def __init__(self, corpus_path: str = CORPUS_PATH):
        self.passages = []
        for row in read_jsonl(corpus_path):
            self.passages.append(
                Passage(
                    id=row["id"],
                    document_id=row["documentId"],
                    text=row["text"],
                    tokens=_tokens(row["text"]),
                    vector=_embed(row["text"]),
                )
            )

    def answer(self, question_id: str, question: str) -> SystemResponse:
        started = time.perf_counter()
        q_tokens = _tokens(question)
        q_vector = _embed(question)

        lexical_ranked = sorted(
            self.passages, key=lambda p: -len(q_tokens & p.tokens)
        )
        lexical_ranked = [p for p in lexical_ranked if q_tokens & p.tokens]
        semantic_ranked = sorted(self.passages, key=lambda p: -_cosine(q_vector, p.vector))

        top_lexical_overlap = len(q_tokens & lexical_ranked[0].tokens) if lexical_ranked else 0
        top_semantic_score = _cosine(q_vector, semantic_ranked[0].vector) if semantic_ranked else 0.0

        if top_lexical_overlap < _LEXICAL_FLOOR and top_semantic_score < _SEMANTIC_FLOOR:
            latency_ms = (time.perf_counter() - started) * 1000
            return SystemResponse(
                questionId=question_id, retrievedPassageIds=[], answer=None,
                refused=True, citedPassageIds=[], latencyMs=latency_ms, costUsd=0.0,
            )

        fused = self._fuse(lexical_ranked, semantic_ranked)
        ranked_ids = sorted(fused, key=lambda pid: -fused[pid])[:TOP_K]
        by_id = {p.id: p for p in self.passages}

        top_passage = by_id[ranked_ids[0]]
        sentences = [s.strip() for s in _SENTENCE_RE.split(top_passage.text) if s.strip()] or [top_passage.text]
        best_sentence = max(sentences, key=lambda s: len(q_tokens & _tokens(s)))
        answer = f"{best_sentence} [1]"

        latency_ms = (time.perf_counter() - started) * 1000
        return SystemResponse(
            questionId=question_id,
            retrievedPassageIds=ranked_ids,
            answer=answer,
            refused=False,
            citedPassageIds=[top_passage.id],
            latencyMs=latency_ms,
            costUsd=0.0,
        )

    @staticmethod
    def _fuse(lexical_ranked: list[Passage], semantic_ranked: list[Passage], k: int = 60) -> dict[str, float]:
        fused: dict[str, float] = {}
        for rank, p in enumerate(lexical_ranked, start=1):
            fused[p.id] = fused.get(p.id, 0.0) + 1.0 / (k + rank)
        for rank, p in enumerate(semantic_ranked, start=1):
            fused[p.id] = fused.get(p.id, 0.0) + 1.0 / (k + rank)
        return fused
