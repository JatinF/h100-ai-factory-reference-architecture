"""Parse nccl-tests text output and compare it with a sizing gate.

The parser does not decide that a number is a production measurement.
Callers choose the evidence class when they record a result.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path


def largest_inplace_busbw(text: str) -> float:
    """Return in-place busbw (GB/s) from the largest message-size row."""
    best_size = -1
    best_busbw = None
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split()
        # Columns: size, count, type, redop, root,
        # out-of-place time/algbw/busbw/wrong, in-place time/algbw/busbw/wrong.
        if len(parts) < 12:
            continue
        try:
            size = int(parts[0])
            busbw = float(parts[11])
        except ValueError:
            continue
        if size >= best_size:
            best_size = size
            best_busbw = busbw
    if best_busbw is None:
        raise ValueError("No nccl-tests data row found. Expected a size column and an in-place busbw column.")
    return best_busbw


def coefficient_of_variation(samples: list[float]) -> float:
    if len(samples) < 2:
        raise ValueError("Coefficient of variation needs at least two samples.")
    mean = statistics.fmean(samples)
    if mean == 0:
        raise ValueError("Coefficient of variation is undefined when the mean is zero.")
    return statistics.stdev(samples) / mean


def passes(value: float, gate: float, comparator: str) -> bool:
    if comparator == ">=":
        return value >= gate
    if comparator == "<=":
        return value <= gate
    if comparator == "==":
        return math.isclose(value, gate)
    raise ValueError(f"Unsupported comparator: {comparator}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logs", nargs="+", type=Path, help="nccl-tests stdout files, one per repetition")
    parser.add_argument("--gate-json", type=Path, required=True)
    parser.add_argument("--gate-name", required=True)
    parser.add_argument(
        "--evidence-class",
        default="UNCLASSIFIED",
        help="Label printed with the result. Use MEASURED only for a real run you are recording yourself.",
    )
    args = parser.parse_args()
    gate_doc = json.loads(args.gate_json.read_text(encoding="utf-8"))
    gate = gate_doc["gates"][args.gate_name]
    samples = [largest_inplace_busbw(path.read_text(encoding="utf-8")) for path in args.logs]
    cv = coefficient_of_variation(samples) if len(samples) > 1 else None
    worst = min(samples)
    bandwidth_ok = passes(worst, gate["value"], gate["comparator"])
    cv_gate = gate_doc["gates"]["nccl_repeat_cv_max"]
    cv_ok = True if cv is None else passes(cv, cv_gate["value"], cv_gate["comparator"])
    report = {
        "evidence_class": args.evidence_class,
        "gate": args.gate_name,
        "samples_GBps": samples,
        "worst_GBps": worst,
        "cv": cv,
        "bandwidth_pass": bandwidth_ok,
        "cv_pass": cv_ok,
        "pass": bandwidth_ok and cv_ok,
    }
    print(json.dumps(report, indent=2))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
