"""Parser test. The fixture is labeled EXAMPLE and is not a storage measurement."""

import unittest
from pathlib import Path

from parse_ior import max_GBps

FIXTURE = Path(__file__).with_name("fixtures") / "example_ior.txt"


class IorParserTests(unittest.TestCase):
    def test_fixture_is_labeled_example(self):
        text = FIXTURE.read_text(encoding="utf-8")
        self.assertIn("EXAMPLE", text)
        self.assertIn("NOT A MEASUREMENT", text)

    def test_decimal_megabytes_convert_to_gigabytes(self):
        text = FIXTURE.read_text(encoding="utf-8")
        self.assertAlmostEqual(max_GBps(text, "Read"), 52.5)
        self.assertAlmostEqual(max_GBps(text, "Write"), 41.25)


if __name__ == "__main__":
    unittest.main()
