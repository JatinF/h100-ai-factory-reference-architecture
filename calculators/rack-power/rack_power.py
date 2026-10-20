"""Print the rack power and heat plan from the sizing model.

This wrapper does not keep a second copy of the wattage. Change an assumption
in calc/size_factory.py and both the worksheet and this view move together.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "calc"))

from size_factory import build_model  # noqa: E402


def rack_view(model: dict | None = None) -> dict:
    sized = model or build_model()
    power = sized["power"]
    return {
        "evidence_class": "DERIVED",
        "measured_results": 0,
        "profile": "A",
        "note": (
            "Profile A places two DGX systems in each compute rack. "
            "Profile B (four systems, 40.8 kW) is allowed only after facilities "
            "accepts the power-path and cooling gates. Path capacity is redundant "
            "capacity and is not added to the IT load."
        ),
        "pod_epp_W": power["pod_epp_W"],
        "compute_epp_W": power["compute_epp_W"],
        "support_epp_W": power["support_epp_W"],
        "compute_racks": power["compute_racks"],
        "compute_rack_epp_W": power["compute_rack_epp_W"],
        "compute_rack_paths": power["compute_rack_paths"],
        "compute_path_minimum_W": power["compute_path_minimum_W"],
        "support_rack_feed_minimum_W": power["support_rack_feed_minimum_W"],
        "cooling_plan_BTU_h": power["cooling_plan_BTU_h"],
        "cooling_plan_tons": power["cooling_plan_tons"],
        "facility_airflow_CFM": power["facility_airflow_CFM"],
        "dgx_nameplate_airflow_CFM": power["dgx_nameplate_airflow_CFM"],
        "storage_epp_W": power["storage_epp_W"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    payload = json.dumps(rack_view(), indent=2)
    if args.json:
        args.json.write_text(payload + "\n", encoding="utf-8", newline="\n")
    else:
        print(payload)


if __name__ == "__main__":
    main()
