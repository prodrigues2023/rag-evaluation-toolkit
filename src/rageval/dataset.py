import json
from pathlib import Path

from .config import GOLDEN_SET_PATH
from .schemas import DatasetItem


def read_jsonl(path: str) -> list[dict]:
    rows = []
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_dataset(path: str = GOLDEN_SET_PATH) -> list[DatasetItem]:
    return [DatasetItem(**row) for row in read_jsonl(path)]
