"""Pydantic mirror of contracts/schemas/*.json -- kept hand-in-hand with
those deliberately.
"""
from typing import Literal, Optional

from pydantic import BaseModel, Field


class DatasetItem(BaseModel):
    id: str
    question: str
    ground_truth_passages: list[str]
    reference_answer: Optional[str] = None
    answerable: bool
    slice: Literal[
        "straightforward_factual",
        "multi_passage_synthesis",
        "ambiguous_underspecified",
        "unanswerable",
        "adversarial_phrasing",
        "temporal",
    ]
    difficulty: Optional[str] = None
    source: Optional[str] = None
    added: str
    reviewed: str


class SystemResponse(BaseModel):
    questionId: str
    retrievedPassageIds: list[str]
    answer: Optional[str]
    refused: bool
    citedPassageIds: list[str]
    latencyMs: float
    costUsd: Optional[float] = None


class Provenance(BaseModel):
    datasetId: str
    datasetVersion: str
    systemVersion: str
    judgeModel: str
    judgePromptVersion: str
    startedAt: str
    completedAt: str


class ItemResult(BaseModel):
    questionId: str
    slice: str
    contextRecall: Optional[float] = None
    contextPrecision: Optional[float] = None
    mrr: Optional[float] = None
    ndcg: Optional[float] = None
    faithfulness: Optional[float] = None
    answerRelevance: Optional[float] = None
    answerCorrectness: Optional[float] = None
    refusalCorrect: Optional[bool] = None
    citationValidity: Optional[float] = None
    latencyMs: Optional[float] = None
    costUsd: Optional[float] = None
    judgeReasons: dict[str, list[str]] = Field(default_factory=dict)


class SliceAggregate(BaseModel):
    itemCount: int
    contextRecall: Optional[float] = None
    faithfulness: Optional[float] = None
    refusalAccuracy: Optional[float] = None


class Cost(BaseModel):
    totalUsd: float
    judgeCallCount: int


class Result(BaseModel):
    runId: str
    provenance: Provenance
    items: list[ItemResult]
    perSlice: dict[str, SliceAggregate]
    overallByMetric: dict[str, float]
    cost: Cost
