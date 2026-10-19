"""Lock the sizing arithmetic. These tests do not claim hardware measurements."""

import json
import unittest
from pathlib import Path

from size_factory import (
    ASSUMPTION_CHECKPOINT_BYTES_PER_PARAM,
    ASSUMPTION_CONCURRENT_LARGE_CHECKPOINTS,
    ASSUMPTION_DRIVE_TB,
    ASSUMPTION_DRIVES_PER_STRIPE,
    ASSUMPTION_IMAGING_GLOBAL_BATCH,
    ASSUMPTION_IMAGING_IO_BUDGET_S,
    ASSUMPTION_IMAGING_SAMPLE_BYTES,
    ASSUMPTION_INTERNODE_GATE_FRACTION,
    ASSUMPTION_INTRANODE_GATE_ROUND_GBPS,
    ASSUMPTION_NODE_COUNT,
    ASSUMPTION_PARAMS_LARGE,
    ASSUMPTION_PARAMS_MEDIUM,
    ASSUMPTION_READ_GBPS_PER_GPU,
    ASSUMPTION_STORAGE_NIC_GBPS,
    ASSUMPTION_STORAGE_NICS_PER_NODE,
    SPEC_DGX_MAX_POWER_W,
    SPEC_GPUS_PER_NODE,
    SPEC_H100_FP8_SPARSE_TFLOPS,
    SPEC_H100_HBM3_GB,
    SPEC_H100_NVLINK_TOTAL_GBps,
    SPEC_NDR_GBPS,
    build_model,
    checkpoint_bytes,
)


class SizingTests(unittest.TestCase):
    def setUp(self):
        self.model = build_model()

    def test_checkpoint_byte_formula(self):
        self.assertEqual(ASSUMPTION_CHECKPOINT_BYTES_PER_PARAM, 14)
        self.assertEqual(checkpoint_bytes(ASSUMPTION_PARAMS_MEDIUM), 980_000_000_000)
        self.assertEqual(checkpoint_bytes(ASSUMPTION_PARAMS_LARGE), 5_670_000_000_000)

    def test_cluster_counts_follow_four_by_eight(self):
        cluster = self.model["cluster"]
        self.assertEqual(cluster["gpus"], 32)
        self.assertEqual(cluster["hbm3_GB"], 32 * SPEC_H100_HBM3_GB)
        self.assertEqual(cluster["nvlink_total_GBps_per_gpu"], SPEC_H100_NVLINK_TOTAL_GBps)
        self.assertEqual(cluster["nvlink_unidirectional_GBps_per_gpu"], 450)
        self.assertAlmostEqual(cluster["fp8_sparse_PFLOPS"], 32 * SPEC_H100_FP8_SPARSE_TFLOPS / 1000)
        self.assertAlmostEqual(cluster["fp8_dense_PFLOPS"], cluster["fp8_sparse_PFLOPS"] / 2)

    def test_storage_bandwidth_models(self):
        storage = self.model["storage"]
        imaging = (
            ASSUMPTION_IMAGING_GLOBAL_BATCH
            * ASSUMPTION_IMAGING_SAMPLE_BYTES
            / ASSUMPTION_IMAGING_IO_BUDGET_S
            / 1_000_000_000
        )
        per_gpu = ASSUMPTION_READ_GBPS_PER_GPU * ASSUMPTION_NODE_COUNT * SPEC_GPUS_PER_NODE
        self.assertAlmostEqual(storage["imaging_read_GBps"], imaging)
        self.assertAlmostEqual(storage["per_gpu_read_model_GBps"], per_gpu)
        self.assertAlmostEqual(storage["single_large_checkpoint_write_GBps"], 18.9)
        self.assertAlmostEqual(
            storage["concurrent_checkpoint_write_GBps"],
            18.9 * ASSUMPTION_CONCURRENT_LARGE_CHECKPOINTS,
        )
        self.assertGreater(storage["storable_after_free_space_TB"], storage["working_set_TB"])
        self.assertEqual(storage["drives_per_stripe"], ASSUMPTION_DRIVES_PER_STRIPE)
        self.assertGreaterEqual(
            storage["stripes"] * ASSUMPTION_DRIVES_PER_STRIPE * ASSUMPTION_DRIVE_TB,
            storage["raw_minimum_TB"],
        )

    def test_attachment_can_carry_the_gates(self):
        storage = self.model["storage"]
        gates = self.model["gates"]
        line_rate = (
            ASSUMPTION_NODE_COUNT
            * ASSUMPTION_STORAGE_NICS_PER_NODE
            * ASSUMPTION_STORAGE_NIC_GBPS
            / 8
        )
        self.assertAlmostEqual(storage["attachment_line_rate_GBps"], line_rate)
        self.assertGreater(storage["attachment_goodput_GBps"], gates["storage_read_GBps"]["value"])
        self.assertGreater(storage["attachment_goodput_GBps"], gates["storage_write_GBps"]["value"])

    def test_gates_stay_below_published_peaks(self):
        gates = self.model["gates"]
        self.assertGreaterEqual(
            gates["nccl_intranode_allreduce_busbw_GBps"]["value"],
            0.75 * 450,
        )
        self.assertLess(
            gates["nccl_intranode_allreduce_busbw_GBps"]["value"],
            SPEC_H100_NVLINK_TOTAL_GBps,
        )
        self.assertEqual(
            gates["nccl_intranode_allreduce_busbw_GBps"]["value"],
            ASSUMPTION_INTRANODE_GATE_ROUND_GBPS,
        )
        self.assertAlmostEqual(
            gates["nccl_internode_allreduce_busbw_GBps"]["value"],
            ASSUMPTION_INTERNODE_GATE_FRACTION * (SPEC_NDR_GBPS / 8),
        )
        self.assertEqual(gates["storage_read_GBps"]["value"], 48)
        self.assertAlmostEqual(gates["storage_write_GBps"]["value"], 37.8)

    def test_power_paths_follow_half_rack_rule(self):
        power = self.model["power"]
        self.assertEqual(power["compute_epp_W"], 4 * SPEC_DGX_MAX_POWER_W)
        self.assertEqual(power["compute_racks"], 2)
        self.assertEqual(power["compute_rack_epp_W"], 2 * SPEC_DGX_MAX_POWER_W)
        self.assertEqual(power["compute_path_minimum_W"], SPEC_DGX_MAX_POWER_W)
        self.assertEqual(power["compute_rack_paths"], 3)
        self.assertGreater(
            power["cooling_plan_BTU_h"],
            power["dgx_heat_planning_guide_BTU_h"],
        )
        self.assertGreater(power["dgx_heat_user_guide_BTU_h"], power["dgx_heat_planning_guide_BTU_h"])

    def test_report_has_no_measured_class(self):
        blob = json_blob(self.model)
        self.assertNotIn('"evidence_class": "MEASURED"', blob)
        self.assertIn("no MEASURED", self.model["evidence_policy"])

    def test_committed_worksheet_matches_the_model(self):
        committed = json.loads(
            Path(__file__).with_name("sizing_report.json").read_text(encoding="utf-8")
        )
        fresh = json.loads(json.dumps(self.model))
        self.assertEqual(committed, fresh)


def json_blob(model: dict) -> str:
    return json.dumps(model)


if __name__ == "__main__":
    unittest.main()
