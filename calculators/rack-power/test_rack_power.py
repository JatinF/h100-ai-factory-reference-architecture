import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "calc"))

from rack_power import rack_view  # noqa: E402
from size_factory import build_model  # noqa: E402


class RackPowerTests(unittest.TestCase):
    def test_view_matches_the_sizing_model(self) -> None:
        sized = build_model()
        view = rack_view(sized)
        self.assertEqual(view["pod_epp_W"], sized["power"]["pod_epp_W"])
        self.assertEqual(view["compute_rack_epp_W"], 20_400)
        self.assertEqual(view["compute_path_minimum_W"], 10_200)
        self.assertEqual(view["measured_results"], 0)
        self.assertEqual(view["compute_racks"], 2)


if __name__ == "__main__":
    unittest.main()
