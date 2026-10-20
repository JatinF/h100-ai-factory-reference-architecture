import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from generate_phantom import (  # noqa: E402
    FORBIDDEN_METADATA_KEYS,
    phantom_metadata,
    phantom_voxels,
    write_phantom,
)


class PhantomTests(unittest.TestCase):
    def test_metadata_has_no_patient_fields(self) -> None:
        meta = phantom_metadata()
        self.assertTrue(FORBIDDEN_METADATA_KEYS.isdisjoint(meta))
        blob = json.dumps(meta)
        for key in FORBIDDEN_METADATA_KEYS:
            self.assertNotIn(key, blob)
        self.assertEqual(meta["patient_records"], 0)
        self.assertEqual(meta["evidence_class"], "EXAMPLE")
        self.assertTrue(meta["study_id"].startswith("SYN-"))

    def test_volume_is_deterministic(self) -> None:
        first = phantom_voxels()
        second = phantom_voxels()
        self.assertEqual(first, second)
        self.assertEqual(len(first), 64 * 64 * 32)
        meta = phantom_metadata()
        self.assertEqual(meta["bytes"], len(first))

    def test_clinical_study_ids_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            phantom_metadata(study_id="MRN-10001")

    def test_writer_round_trip(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            meta = write_phantom(Path(tmp))
            sidecar = json.loads((Path(tmp) / "phantom.json").read_text(encoding="utf-8"))
            self.assertEqual(sidecar, meta)
            self.assertEqual((Path(tmp) / "phantom.bin").stat().st_size, meta["bytes"])


if __name__ == "__main__":
    unittest.main()
