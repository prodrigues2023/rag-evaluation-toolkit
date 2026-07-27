"""The regression gate (ADR-0006): re-run the worked example and compare
`overallByMetric` against a stored baseline. A metric that drops more than
the tolerance fails the gate; the CI Action wires this to a PR comment and
a non-zero exit code (Milestone 3).
"""
import json
import sys
from pathlib import Path

from .config import BASELINE_PATH, REGRESSION_TOLERANCE
from .runner import run_evaluation


def print_report(result) -> None:
    print(f"\nrun {result.runId}  (judge: {result.provenance.judgeModel})")
    print("\n=== per-slice ===")
    for slice_name, agg in result.perSlice.items():
        print(
            f"  {slice_name:28s} n={agg.itemCount:2d}  "
            f"contextRecall={agg.contextRecall if agg.contextRecall is not None else '—'}  "
            f"faithfulness={agg.faithfulness if agg.faithfulness is not None else '—'}  "
            f"refusalAccuracy={agg.refusalAccuracy if agg.refusalAccuracy is not None else '—'}"
        )
    print("\n=== overall (never a single aggregate -- one number per metric, ADR-0002) ===")
    for metric, value in result.overallByMetric.items():
        print(f"  {metric:20s} {value:.3f}")
    print(f"\n  judge calls made this run: {result.cost.judgeCallCount} (re-running unchanged items costs nothing, ADR-0003)")


def check_regression() -> bool:
    result = run_evaluation()
    print_report(result)

    baseline_path = Path(BASELINE_PATH)
    if not baseline_path.exists():
        print(f"\nno baseline at {BASELINE_PATH}; writing this run as the new baseline")
        baseline_path.parent.mkdir(parents=True, exist_ok=True)
        baseline_path.write_text(json.dumps(result.overallByMetric, indent=2))
        return True

    baseline = json.loads(baseline_path.read_text())
    regressed = False
    print("\n=== regression check ===")
    for metric, value in result.overallByMetric.items():
        base_value = baseline.get(metric)
        if base_value is None:
            continue
        drop = base_value - value
        flag = " <-- REGRESSION" if drop > REGRESSION_TOLERANCE else ""
        print(f"  {metric:20s} baseline={base_value:.3f} current={value:.3f}{flag}")
        if drop > REGRESSION_TOLERANCE:
            regressed = True

    print("\nno regression beyond tolerance" if not regressed else "\nREGRESSION detected")
    return not regressed


if __name__ == "__main__":
    ok = check_regression()
    sys.exit(0 if ok else 1)
