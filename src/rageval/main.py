import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import RUN_DIR
from .runner import run_evaluation

app = FastAPI(title="rag-evaluation-toolkit (reference implementation)")

_CONSOLE_DIR = Path(os.environ.get("CONSOLE_DIR", "console")).resolve()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/run")
def post_run() -> dict:
    result = run_evaluation()
    results_dir = Path(RUN_DIR) / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / f"{result.runId}.json").write_text(result.model_dump_json(indent=2))
    return result.model_dump()


@app.get("/results")
def list_results() -> list[dict]:
    results_dir = Path(RUN_DIR) / "results"
    if not results_dir.exists():
        return []
    summaries = []
    for path in sorted(results_dir.glob("*.json")):
        data = json.loads(path.read_text())
        summaries.append(
            {
                "runId": data["runId"],
                "completedAt": data["provenance"]["completedAt"],
                "judgeModel": data["provenance"]["judgeModel"],
                "itemCount": len(data["items"]),
            }
        )
    return summaries


@app.get("/results/{run_id}")
def get_result(run_id: str) -> dict:
    path = Path(RUN_DIR) / "results" / f"{run_id}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="no such result")
    return json.loads(path.read_text())


if _CONSOLE_DIR.exists():
    app.mount("/console", StaticFiles(directory=str(_CONSOLE_DIR), html=True), name="console")

    @app.get("/")
    def root():
        return FileResponse(str(_CONSOLE_DIR / "index.html"))
