import os

RUN_DIR = os.environ.get("RUN_DIR", "runs")
CORPUS_PATH = os.environ.get("CORPUS_PATH", "examples/corpus/passages.jsonl")
GOLDEN_SET_PATH = os.environ.get("GOLDEN_SET_PATH", "examples/golden-set.jsonl")
BASELINE_PATH = os.environ.get("BASELINE_PATH", "relevance/baseline.json")

TOP_K = 5

# Judge model + prompt versions -- recorded in every Result.provenance
# (ADR-0005) so a score is never reported without what produced it.
JUDGE_PROMPT_VERSION_FAITHFULNESS = "faithfulness-v1"
JUDGE_PROMPT_VERSION_ANSWER_RELEVANCE = "answer-relevance-v1"

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
JUDGE_MODEL_STUB = "stub-substring-judge-v1"
JUDGE_MODEL_REAL = "claude-haiku-4-5-20251001"

SYSTEM_VERSION = "reference-system-v1"

# Regression gate tolerance (ADR-0006) -- a metric drop larger than this
# fails the gate; smaller is treated as noise.
REGRESSION_TOLERANCE = 0.02
