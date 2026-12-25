import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from go_nogo import REQUIRED_TESTS, evaluate, load_records, render_markdown  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _record(test_id: str, log: str, **overrides: object) -> dict:
    record: dict[str, object] = {
        "test_id": test_id,
        "evidence_class": "MEASURED",
        "result": "pass",
        "vendor": "Example Vendor",
        "chassis": "Example Chassis",
        "serials": ["SN-1"],
        "operator": "Ada Operator",
        "software_manifest": "manifest-1",
        "started_at": "2026-10-19T12:00:00Z",
        "log": log,
    }
    record.update(overrides)
    return record


class GoNoGoTests(unittest.TestCase):
    def test_published_repository_is_no_go(self) -> None:
        result = evaluate(load_records())
        self.assertEqual(result["decision"], "NO-GO")
        self.assertEqual(result["measured_passes"], 0)
        report = (ROOT / "acceptance" / "go-nogo-report.md").read_text(encoding="utf-8")
        self.assertEqual(report, render_markdown(result))
        self.assertIn("**Decision: NO-GO**", report)
        self.assertNotIn("| pass |", report)

    def test_example_class_does_not_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            log = root / "log.txt"
            log.write_text("raw\n", encoding="utf-8")
            result = evaluate(
                [_record("gpu-health", "log.txt", evidence_class="EXAMPLE")],
                root,
            )
        self.assertEqual(result["rows"][0]["status"], "fail")
        self.assertEqual(result["decision"], "NO-GO")

    def test_complete_evidence_is_go(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            log = root / "log.txt"
            log.write_text("raw\n", encoding="utf-8")
            records = [_record(test_id, "log.txt") for test_id, _, _ in REQUIRED_TESTS]
            result = evaluate(records, root)
        self.assertEqual(result["decision"], "GO")
        self.assertEqual(result["measured_passes"], len(REQUIRED_TESTS))

    def test_loader_rejects_a_non_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "evidence.json"
            path.write_text(json.dumps({"records": {}}), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_records(path)


if __name__ == "__main__":
    unittest.main()
