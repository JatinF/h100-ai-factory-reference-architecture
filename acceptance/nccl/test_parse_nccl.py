"""Parser tests use a synthetic fixture. The fixture is not a measurement."""

import unittest
from pathlib import Path

from parse_nccl import coefficient_of_variation, largest_inplace_busbw, passes

FIXTURE = Path(__file__).with_name("fixtures") / "example_all_reduce.txt"


class ParserTests(unittest.TestCase):
    def test_fixture_is_labeled_example(self):
        text = FIXTURE.read_text(encoding="utf-8")
        self.assertIn("EXAMPLE", text)
        self.assertIn("NOT A MEASUREMENT", text)

    def test_largest_row_inplace_busbw(self):
        self.assertAlmostEqual(largest_inplace_busbw(FIXTURE.read_text(encoding="utf-8")), 451.2)

    def test_cv_and_comparators(self):
        self.assertAlmostEqual(coefficient_of_variation([100, 110, 90]), 0.1)
        self.assertTrue(passes(350, 350, ">="))
        self.assertFalse(passes(349.9, 350, ">="))
        self.assertTrue(passes(0.04, 0.05, "<="))


if __name__ == "__main__":
    unittest.main()
