"""Parse the Max Read / Max Write lines from IOR output.

IOR's parenthetical MB/sec uses decimal megabytes. Divide by 1,000 to compare
with the worksheet gates, which use decimal GB/s.
"""

from __future__ import annotations

import argparse
import json
import re
import sys


def max_GBps(text: str, label: str) -> float:
    match = re.search(
        rf"Max {label}:\s+[0-9.]+\s+MiB/sec\s+\(([0-9.]+)\s+MB/sec\)",
        text,
    )
    if not match:
        raise ValueError(
            f"Could not parse Max {label} from IOR output. "
            "Record the run manually instead of guessing a number."
        )
    return float(match.group(1)) / 1000.0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log")
    parser.add_argument("--gate-json", required=True)
    parser.add_argument("--evidence-class", default="UNCLASSIFIED")
    args = parser.parse_args()
    text = open(args.log, encoding="utf-8", errors="replace").read()
    gates = json.load(open(args.gate_json, encoding="utf-8"))["gates"]
    read = max_GBps(text, "Read")
    write = max_GBps(text, "Write")
    report = {
        "evidence_class": args.evidence_class,
        "read_GBps": read,
        "write_GBps": write,
        "read_pass": read >= gates["storage_read_GBps"]["value"],
        "write_pass": write >= gates["storage_write_GBps"]["value"],
    }
    report["pass"] = report["read_pass"] and report["write_pass"]
    print(json.dumps(report, indent=2))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
