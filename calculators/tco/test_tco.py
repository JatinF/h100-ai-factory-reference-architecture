"""The cost page and the Python model must describe the same assumptions."""

from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tco_model import build_tco, render_compare_html  # noqa: E402

HERE = Path(__file__).resolve().parent


class TcoTests(unittest.TestCase):
    def test_power_comes_from_the_sizing_model(self) -> None:
        sys.path.insert(0, str(HERE.parents[1] / "calc"))
        from size_factory import build_model

        self.assertEqual(build_tco()["pod_epp_W"], build_model()["power"]["pod_epp_W"])
        self.assertEqual(build_tco()["gpus"], 32)
        self.assertEqual(build_tco()["measured_results"], 0)

    def test_cash_identities(self) -> None:
        model = build_tco()
        capex = 4 * 350_000 + 450_000
        self.assertEqual(model["capex_usd"], capex)
        annual = (
            model["annual_power_usd"]
            + model["annual_support_usd"]
            + model["annual_staff_usd"]
        )
        self.assertAlmostEqual(model["annual_opex_usd"], annual)
        self.assertAlmostEqual(model["onprem_cash_3yr_usd"], capex + annual * 3)
        self.assertAlmostEqual(model["annual_support_usd"], 0.08 * capex)
        self.assertEqual(model["egress_3yr_usd"], 4_000 + 1_600 * 3)
        gpu_hours = 32 * 8760 * 0.70 * 3
        self.assertEqual(model["gpu_hours_3yr"], gpu_hours)
        self.assertEqual(model["cloud_ondemand_cash_3yr_usd"], gpu_hours * 3.50 + 8_800)
        self.assertAlmostEqual(
            model["crossover_usd_per_gpu_h"],
            (model["onprem_cash_3yr_usd"] - model["egress_3yr_usd"]) / gpu_hours,
        )
        # Depreciation is disclosed and is not added on top of capital cost.
        self.assertAlmostEqual(
            model["onprem_cash_3yr_usd"] + model["depreciation_straight_line_annual_usd"] * 3,
            capex * 2 + annual * 3,
        )

    def test_phi_blocks_cloud_without_changing_cash(self) -> None:
        open_case = build_tco()
        closed = build_tco(phi_residency_required=True)
        self.assertTrue(open_case["cloud_eligible"])
        self.assertFalse(closed["cloud_eligible"])
        self.assertEqual(open_case["onprem_cash_3yr_usd"], closed["onprem_cash_3yr_usd"])
        self.assertIn("NO-GO", closed["recommendation"])

    def test_higher_rate_can_favor_the_pod(self) -> None:
        base = build_tco()
        rich = build_tco(cloud_ondemand_usd_per_gpu_h=base["crossover_usd_per_gpu_h"] + 1)
        self.assertLess(rich["onprem_cash_3yr_usd"], rich["cloud_ondemand_cash_3yr_usd"])

    def test_html_defaults_match_the_model(self) -> None:
        model = build_tco()
        html = (HERE / "compare.html").read_text(encoding="utf-8")
        self.assertEqual(html, render_compare_html(model))
        match = re.search(
            r'<script id="defaults" type="application/json">\s*(.*?)\s*</script>',
            html,
            re.S,
        )
        self.assertIsNotNone(match)
        assert match is not None
        payload = json.loads(match.group(1))
        self.assertEqual(payload["pod_epp_W"], model["pod_epp_W"])
        self.assertEqual(payload["onprem_cash_3yr_usd"], model["onprem_cash_3yr_usd"])
        self.assertEqual(payload["crossover_usd_per_gpu_h"], model["crossover_usd_per_gpu_h"])
        self.assertEqual(payload["measured_results"], 0)
        self.assertIn("MODELED", html)
        self.assertNotIn('"evidence_class": "MEASURED"', html)

    def test_unknown_override_is_rejected(self) -> None:
        with self.assertRaises(KeyError):
            build_tco(street_price_usd=1)


if __name__ == "__main__":
    unittest.main()
