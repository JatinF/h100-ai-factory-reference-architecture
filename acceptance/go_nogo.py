"""Build the customer GO / NO-GO report from filed evidence.

A test counts as passed only when a record is evidence class MEASURED, the
result is pass, and the record names a vendor, a chassis, at least one serial,
an operator, a software manifest, a UTC start, and a log file that exists in
this repository. Example fixtures and empty fields do not pass.

With no such records, the decision is NO-GO. This module does not invent them.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_PATH = ROOT / "benchmarks" / "workload-results" / "evidence.json"

# Names match acceptance/acceptance-matrix.md.
REQUIRED_TESTS = (
    ("gpu-health", "GPU health", "DCGM diagnostics and nvidia-smi"),
    ("nvlink-pcie", "NVLink and PCIe", "DCGM and nvbandwidth"),
    ("nccl-multinode", "Multi-node fabric", "NCCL Tests across 32 GPUs"),
    ("gpu-stress", "GPU stress", "DCGM diagnostics level 3"),
    ("storage", "Storage", "IOR aggregate read and write gates"),
    ("scheduling", "Scheduling", "Slurm allocation, isolation, and recovery"),
    ("fault-tolerance", "Fault tolerance", "Controlled node and fabric failure"),
    ("security", "Security", "Denied access and an audit event"),
    ("handoff", "Handoff", "Named operator, approvals, and rollback"),
)


def load_records(path: Path | None = None) -> list[dict]:
    evidence = path if path is not None else EVIDENCE_PATH
    if not evidence.is_file():
        return []
    payload = json.loads(evidence.read_text(encoding="utf-8"))
    records = payload.get("records", [])
    if not isinstance(records, list):
        raise ValueError("evidence records must be a list")
    return records


def _missing_fields(record: dict, root: Path) -> list[str]:
    missing: list[str] = []
    if record.get("evidence_class") != "MEASURED":
        missing.append("evidence_class MEASURED")
    if record.get("result") != "pass":
        missing.append("result pass")
    if not str(record.get("vendor") or "").strip():
        missing.append("vendor")
    if not str(record.get("chassis") or "").strip():
        missing.append("chassis")
    serials = record.get("serials") or []
    if not isinstance(serials, list) or not any(str(item).strip() for item in serials):
        missing.append("serial")
    if not str(record.get("operator") or "").strip():
        missing.append("operator")
    if not str(record.get("software_manifest") or "").strip():
        missing.append("software manifest")
    started = str(record.get("started_at") or "")
    if not started.endswith("Z") or "T" not in started:
        missing.append("UTC start")
    log = str(record.get("log") or "")
    log_path = (root / log) if log else None
    if log_path is None or not log_path.is_file() or log_path.stat().st_size == 0:
        missing.append("log file")
    return missing


def evaluate(records: list[dict], root: Path | None = None) -> dict:
    root = root or ROOT
    by_test: dict[str, list[dict]] = {}
    for record in records:
        by_test.setdefault(str(record.get("test_id") or ""), []).append(record)

    rows = []
    for test_id, label, tool in REQUIRED_TESTS:
        candidates = by_test.get(test_id, [])
        passing = [
            record
            for record in candidates
            if not _missing_fields(record, root)
        ]
        if passing:
            chosen = passing[-1]
            rows.append(
                {
                    "test_id": test_id,
                    "label": label,
                    "tool": tool,
                    "status": "pass",
                    "reason": (
                        f"{chosen['vendor']} {chosen['chassis']} "
                        f"serial {chosen['serials'][0]}"
                    ),
                }
            )
        elif candidates:
            reason = "; ".join(_missing_fields(candidates[-1], root))
            rows.append(
                {
                    "test_id": test_id,
                    "label": label,
                    "tool": tool,
                    "status": "fail",
                    "reason": f"Record is present and does not meet the filing rule: {reason}",
                }
            )
        else:
            rows.append(
                {
                    "test_id": test_id,
                    "label": label,
                    "tool": tool,
                    "status": "not-run",
                    "reason": "No evidence record is filed.",
                }
            )

    decision = "GO" if all(row["status"] == "pass" for row in rows) else "NO-GO"
    return {
        "decision": decision,
        "measured_passes": sum(row["status"] == "pass" for row in rows),
        "required": len(rows),
        "rows": rows,
    }


def render_markdown(result: dict) -> str:
    lines = [
        "# Automated GO / NO-GO report",
        "",
        f"**Decision: {result['decision']}**",
        "",
        "Generated by `acceptance/go_nogo.py`. A GO requires a `MEASURED` pass "
        "for every row, with vendor, chassis, serial, operator, software manifest, "
        "UTC start, and a log file in the repository. Example fixtures do not count.",
        "",
        f"Measured passes on file: {result['measured_passes']} of {result['required']}.",
        "",
        "| Test | Tool | Status | Why |",
        "| --- | --- | --- | --- |",
    ]
    for row in result["rows"]:
        lines.append(
            f"| {row['label']} | {row['tool']} | {row['status']} | {row['reason']} |"
        )
    lines.extend(
        [
            "",
            "Regenerate with `python acceptance/go_nogo.py`. "
            "Checking GO in `acceptance/signoff-template.md` does not change this report.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--evidence", type=Path)
    parser.add_argument(
        "--strict-exit",
        action="store_true",
        help="Exit 0 on GO and 2 on NO-GO.",
    )
    args = parser.parse_args()
    result = evaluate(load_records(args.evidence))
    text = render_markdown(result)
    if args.report:
        args.report.write_text(text, encoding="utf-8", newline="\n")
    else:
        print(text, end="")
    if args.strict_exit and result["decision"] != "GO":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
