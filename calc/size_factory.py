"""Size the proposed 32-GPU H100 reference pod.

Every figure is tagged with an evidence class:

  SPEC        Published manufacturer or standards figure, cited in docs/sources.md
  ASSUMPTION  A choice made by this reference design
  DERIVED     Arithmetic from SPEC and ASSUMPTION values
  GATE        A pass/fail threshold for a future acceptance test

This module does not read or invent measured results.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


# --- SPEC: NVIDIA H100 SXM product specifications ---
# https://www.nvidia.com/en-us/data-center/h100/
SPEC_H100_HBM3_GB = 80
SPEC_H100_HBM_BANDWIDTH_TBps = 3.35
SPEC_H100_NVLINK_TOTAL_GBps = 900
SPEC_H100_NVLINK_LINKS = 18
SPEC_H100_TDP_W = 700
SPEC_H100_FP8_SPARSE_TFLOPS = 3958
SPEC_H100_FP16_SPARSE_TFLOPS = 1979
SPEC_H100_TF32_SPARSE_TFLOPS = 989
SPEC_H100_FP32_TFLOPS = 67
SPEC_H100_FP64_TFLOPS = 34
SPEC_H100_FP64_TENSOR_TFLOPS = 67

# --- SPEC: NVIDIA DGX H100 ---
# User guide and DGX SuperPOD data-center planning guide.
SPEC_GPUS_PER_NODE = 8
SPEC_DGX_MAX_POWER_W = 10_200
SPEC_DGX_PSU_COUNT = 6
SPEC_DGX_PSU_W = 3_300
SPEC_DGX_PSUS_REQUIRED_FOR_FULL_PERFORMANCE = 4
SPEC_DGX_HEAT_BTU_H_PLANNING_GUIDE = 34_804
SPEC_DGX_HEAT_BTU_H_USER_GUIDE = 38_557
SPEC_DGX_AIRFLOW_CFM = 1_105
SPEC_DGX_WEIGHT_KG = 130.45
SPEC_DGX_SYSTEM_MEMORY_TB = 2
SPEC_DGX_OS_DRIVE_TB = 1.92
SPEC_DGX_OS_DRIVE_COUNT = 2
SPEC_DGX_CACHE_DRIVE_TB = 3.84
SPEC_DGX_CACHE_DRIVE_COUNT = 8
SPEC_DGX_COMPUTE_NICS = 8
SPEC_NDR_GBPS = 400
SPEC_COMPUTE_FABRIC_SWITCHES_BASEPOD_4NODE = 2
SPEC_QM9700_PORTS = 64
SPEC_QM9700_TYPICAL_PASSIVE_W = 747
SPEC_QM9700_MAX_ACTIVE_W = 1_720
SPEC_QM9700_EAP_W = 1_376
SPEC_SN4600C_PORTS_100GBE = 64
SPEC_SN4600C_TYPICAL_PASSIVE_W = 466
SPEC_SN4600C_EPP_W = 820
SPEC_SN2201_EAP_W = 98
SPEC_SN2201_EPP_W = 135
SPEC_MGMT_SERVER_EXAMPLE_EPP_W = 880
SPEC_FACILITY_CFM_PER_KW = 157
SPEC_WATTS_TO_BTU_H = 3.412141633

# --- ASSUMPTION: reference scope ---
ASSUMPTION_NODE_COUNT = 4
ASSUMPTION_STORAGE_NICS_PER_NODE = 2
ASSUMPTION_STORAGE_NIC_GBPS = 100
ASSUMPTION_OOB_SWITCH_COUNT = 2
ASSUMPTION_INBAND_SWITCH_COUNT = 2
ASSUMPTION_MGMT_SERVER_COUNT = 3
ASSUMPTION_DGX_PER_COMPUTE_RACK = 2

# Checkpoint composition for mixed-precision Adam:
# FP32 master weights + FP32 first moment + FP32 second moment + BF16 replica.
ASSUMPTION_CHECKPOINT_BYTES_PER_PARAM = 4 + 4 + 4 + 2
ASSUMPTION_PARAMS_MEDIUM = 70_000_000_000
ASSUMPTION_PARAMS_LARGE = 405_000_000_000
ASSUMPTION_LARGE_EXPERIMENTS = 2
ASSUMPTION_LARGE_CHECKPOINTS_KEPT = 6
ASSUMPTION_MEDIUM_EXPERIMENTS = 6
ASSUMPTION_MEDIUM_CHECKPOINTS_KEPT = 8
ASSUMPTION_CHECKPOINT_WINDOW_S = 300
ASSUMPTION_CONCURRENT_LARGE_CHECKPOINTS = 2

ASSUMPTION_CORPUS_TB = 250
ASSUMPTION_OTHER_DATA_TB = 40
ASSUMPTION_FREE_SPACE_FRACTION = 0.20
ASSUMPTION_EC_DATA = 8
ASSUMPTION_EC_PARITY = 2
ASSUMPTION_DRIVES_PER_STRIPE = ASSUMPTION_EC_DATA + ASSUMPTION_EC_PARITY
ASSUMPTION_DRIVE_TB = 15.36
ASSUMPTION_SPARES_PER_STRIPE = 1

ASSUMPTION_IMAGING_SAMPLE_BYTES = 256_000_000
ASSUMPTION_IMAGING_GLOBAL_BATCH = 64
ASSUMPTION_IMAGING_IO_BUDGET_S = 0.4
ASSUMPTION_READ_GBPS_PER_GPU = 1.5

ASSUMPTION_NIC_GOODPUT_FRACTION = 0.70
ASSUMPTION_INTRANODE_GATE_FRACTION = 0.75
ASSUMPTION_INTERNODE_GATE_FRACTION = 0.70
ASSUMPTION_NCCL_MAX_CV = 0.05

ASSUMPTION_NVME_ACTIVE_W = 20
ASSUMPTION_STORAGE_CHASSIS_OVERHEAD_W = 1_600

# Round intra-node gate to a whole GB/s at or above the fractional target.
ASSUMPTION_INTRANODE_GATE_ROUND_GBPS = 350


def _gbps(bytes_per_second: float) -> float:
    return bytes_per_second / 1_000_000_000


def _tb(num_bytes: int) -> float:
    return num_bytes / 1_000_000_000_000


def checkpoint_bytes(parameter_count: int) -> int:
    return parameter_count * ASSUMPTION_CHECKPOINT_BYTES_PER_PARAM


def build_model() -> dict:
    gpus = ASSUMPTION_NODE_COUNT * SPEC_GPUS_PER_NODE
    hbm_gb = gpus * SPEC_H100_HBM3_GB

    unidirectional_nvlink_GBps = SPEC_H100_NVLINK_TOTAL_GBps / 2
    per_link_each_way_GBps = unidirectional_nvlink_GBps / SPEC_H100_NVLINK_LINKS

    ck_medium = checkpoint_bytes(ASSUMPTION_PARAMS_MEDIUM)
    ck_large = checkpoint_bytes(ASSUMPTION_PARAMS_LARGE)
    checkpoint_bytes_retained = (
        ASSUMPTION_LARGE_EXPERIMENTS * ASSUMPTION_LARGE_CHECKPOINTS_KEPT * ck_large
        + ASSUMPTION_MEDIUM_EXPERIMENTS * ASSUMPTION_MEDIUM_CHECKPOINTS_KEPT * ck_medium
    )
    working_set_bytes = (
        int(ASSUMPTION_CORPUS_TB * 1_000_000_000_000)
        + checkpoint_bytes_retained
        + int(ASSUMPTION_OTHER_DATA_TB * 1_000_000_000_000)
    )
    usable_min_bytes = int(
        math.ceil(working_set_bytes / (1 - ASSUMPTION_FREE_SPACE_FRACTION))
    )
    ec_efficiency = ASSUMPTION_EC_DATA / ASSUMPTION_DRIVES_PER_STRIPE
    raw_min_bytes = int(math.ceil(usable_min_bytes / ec_efficiency))

    stripe_bytes = int(ASSUMPTION_DRIVES_PER_STRIPE * ASSUMPTION_DRIVE_TB * 1_000_000_000_000)
    stripes = int(math.ceil(raw_min_bytes / stripe_bytes))
    data_parity_drives = stripes * ASSUMPTION_DRIVES_PER_STRIPE
    spare_drives = stripes * ASSUMPTION_SPARES_PER_STRIPE
    installed_drives = data_parity_drives + spare_drives
    raw_installed_bytes = int(data_parity_drives * ASSUMPTION_DRIVE_TB * 1_000_000_000_000)
    usable_installed_bytes = int(raw_installed_bytes * ec_efficiency)
    storable_bytes = int(usable_installed_bytes * (1 - ASSUMPTION_FREE_SPACE_FRACTION))

    imaging_read_Bps = (
        ASSUMPTION_IMAGING_GLOBAL_BATCH
        * ASSUMPTION_IMAGING_SAMPLE_BYTES
        / ASSUMPTION_IMAGING_IO_BUDGET_S
    )
    per_gpu_read_GBps = ASSUMPTION_READ_GBPS_PER_GPU * gpus
    single_checkpoint_write_Bps = ck_large / ASSUMPTION_CHECKPOINT_WINDOW_S
    concurrent_write_Bps = (
        single_checkpoint_write_Bps * ASSUMPTION_CONCURRENT_LARGE_CHECKPOINTS
    )

    read_gate_GBps = max(_gbps(imaging_read_Bps), per_gpu_read_GBps)
    write_gate_GBps = _gbps(concurrent_write_Bps)

    storage_line_rate_GBps = (
        ASSUMPTION_NODE_COUNT
        * ASSUMPTION_STORAGE_NICS_PER_NODE
        * ASSUMPTION_STORAGE_NIC_GBPS
        / 8
    )
    storage_goodput_GBps = storage_line_rate_GBps * ASSUMPTION_NIC_GOODPUT_FRACTION

    nic_line_rate_GBps = SPEC_NDR_GBPS / 8
    intranode_unidirectional_GBps = unidirectional_nvlink_GBps
    intranode_fractional_gate = (
        ASSUMPTION_INTRANODE_GATE_FRACTION * intranode_unidirectional_GBps
    )
    intranode_gate = ASSUMPTION_INTRANODE_GATE_ROUND_GBPS
    internode_gate = ASSUMPTION_INTERNODE_GATE_FRACTION * nic_line_rate_GBps

    node_fp8_sparse_pflops = SPEC_GPUS_PER_NODE * SPEC_H100_FP8_SPARSE_TFLOPS / 1000
    node_fp8_dense_pflops = node_fp8_sparse_pflops / 2

    storage_drive_power_w = installed_drives * ASSUMPTION_NVME_ACTIVE_W
    storage_epp_w = storage_drive_power_w + ASSUMPTION_STORAGE_CHASSIS_OVERHEAD_W

    compute_epp_w = ASSUMPTION_NODE_COUNT * SPEC_DGX_MAX_POWER_W
    ib_epp_w = SPEC_COMPUTE_FABRIC_SWITCHES_BASEPOD_4NODE * SPEC_QM9700_MAX_ACTIVE_W
    inband_epp_w = ASSUMPTION_INBAND_SWITCH_COUNT * SPEC_SN4600C_EPP_W
    oob_epp_w = ASSUMPTION_OOB_SWITCH_COUNT * SPEC_SN2201_EPP_W
    mgmt_epp_w = ASSUMPTION_MGMT_SERVER_COUNT * SPEC_MGMT_SERVER_EXAMPLE_EPP_W
    support_epp_w = ib_epp_w + inband_epp_w + oob_epp_w + mgmt_epp_w + storage_epp_w
    pod_epp_w = compute_epp_w + support_epp_w

    compute_racks = math.ceil(ASSUMPTION_NODE_COUNT / ASSUMPTION_DGX_PER_COMPUTE_RACK)
    rack_compute_epp_w = ASSUMPTION_DGX_PER_COMPUTE_RACK * SPEC_DGX_MAX_POWER_W
    path_min_w = rack_compute_epp_w * 0.5

    dgx_heat_planning_btu = ASSUMPTION_NODE_COUNT * SPEC_DGX_HEAT_BTU_H_PLANNING_GUIDE
    dgx_heat_userguide_btu = ASSUMPTION_NODE_COUNT * SPEC_DGX_HEAT_BTU_H_USER_GUIDE
    other_heat_btu = support_epp_w * SPEC_WATTS_TO_BTU_H
    # Size cooling to the higher of the two published DGX heat figures.
    cooling_btu = max(dgx_heat_planning_btu, dgx_heat_userguide_btu) + other_heat_btu
    facility_cfm = (pod_epp_w / 1000) * SPEC_FACILITY_CFM_PER_KW
    nameplate_cfm = ASSUMPTION_NODE_COUNT * SPEC_DGX_AIRFLOW_CFM

    local_cache_tb = (
        ASSUMPTION_NODE_COUNT * SPEC_DGX_CACHE_DRIVE_COUNT * SPEC_DGX_CACHE_DRIVE_TB
    )

    return {
        "evidence_policy": (
            "SPEC, ASSUMPTION, and DERIVED values describe the proposed design. "
            "GATE values are future pass/fail thresholds. "
            "This file contains no MEASURED results."
        ),
        "cluster": {
            "nodes": ASSUMPTION_NODE_COUNT,
            "gpus": gpus,
            "hbm3_GB": hbm_gb,
            "hbm_bandwidth_TBps": gpus * SPEC_H100_HBM_BANDWIDTH_TBps,
            "fp8_sparse_PFLOPS": ASSUMPTION_NODE_COUNT * node_fp8_sparse_pflops,
            "fp8_dense_PFLOPS": ASSUMPTION_NODE_COUNT * node_fp8_dense_pflops,
            "fp16_sparse_PFLOPS": gpus * SPEC_H100_FP16_SPARSE_TFLOPS / 1000,
            "fp64_TFLOPS": gpus * SPEC_H100_FP64_TFLOPS,
            "nvlink_total_GBps_per_gpu": SPEC_H100_NVLINK_TOTAL_GBps,
            "nvlink_unidirectional_GBps_per_gpu": unidirectional_nvlink_GBps,
            "nvlink_per_link_each_way_GBps": per_link_each_way_GBps,
        },
        "storage": {
            "checkpoint_medium_TB": _tb(ck_medium),
            "checkpoint_large_TB": _tb(ck_large),
            "checkpoint_retained_TB": _tb(checkpoint_bytes_retained),
            "working_set_TB": _tb(working_set_bytes),
            "usable_minimum_TB": _tb(usable_min_bytes),
            "raw_minimum_TB": _tb(raw_min_bytes),
            "stripes": stripes,
            "drives_per_stripe": ASSUMPTION_DRIVES_PER_STRIPE,
            "spare_drives": spare_drives,
            "installed_drives": installed_drives,
            "drive_TB": ASSUMPTION_DRIVE_TB,
            "raw_installed_TB": _tb(raw_installed_bytes),
            "usable_installed_TB": _tb(usable_installed_bytes),
            "storable_after_free_space_TB": _tb(storable_bytes),
            "imaging_read_GBps": _gbps(imaging_read_Bps),
            "per_gpu_read_model_GBps": per_gpu_read_GBps,
            "single_large_checkpoint_write_GBps": _gbps(single_checkpoint_write_Bps),
            "concurrent_checkpoint_write_GBps": write_gate_GBps,
            "attachment_line_rate_GBps": storage_line_rate_GBps,
            "attachment_goodput_GBps": storage_goodput_GBps,
            "local_cache_TB_raid0": local_cache_tb,
            "planning_epp_W": storage_epp_w,
        },
        "power": {
            "compute_epp_W": compute_epp_w,
            "infiniband_epp_W": ib_epp_w,
            "inband_epp_W": inband_epp_w,
            "oob_epp_W": oob_epp_w,
            "management_epp_W": mgmt_epp_w,
            "storage_epp_W": storage_epp_w,
            "support_epp_W": support_epp_w,
            "pod_epp_W": pod_epp_w,
            "compute_racks": compute_racks,
            "compute_rack_epp_W": rack_compute_epp_w,
            "compute_rack_paths": 3,
            "compute_path_minimum_W": path_min_w,
            "support_rack_feed_minimum_W": support_epp_w,
            "dgx_heat_planning_guide_BTU_h": dgx_heat_planning_btu,
            "dgx_heat_user_guide_BTU_h": dgx_heat_userguide_btu,
            "support_heat_BTU_h": other_heat_btu,
            "cooling_plan_BTU_h": cooling_btu,
            "cooling_plan_tons": cooling_btu / 12_000,
            "facility_airflow_CFM": facility_cfm,
            "dgx_nameplate_airflow_CFM": nameplate_cfm,
            "server_weight_kg": ASSUMPTION_NODE_COUNT * SPEC_DGX_WEIGHT_KG,
        },
        "gates": {
            "gpu_count": {
                "value": gpus,
                "comparator": "==",
                "unit": "GPUs",
                "evidence_class": "DERIVED",
            },
            "storage_read_GBps": {
                "value": read_gate_GBps,
                "comparator": ">=",
                "unit": "GB/s",
                "evidence_class": "GATE",
            },
            "storage_write_GBps": {
                "value": write_gate_GBps,
                "comparator": ">=",
                "unit": "GB/s",
                "evidence_class": "GATE",
            },
            "nccl_intranode_allreduce_busbw_GBps": {
                "value": intranode_gate,
                "fractional_target_GBps": intranode_fractional_gate,
                "comparator": ">=",
                "unit": "GB/s",
                "evidence_class": "GATE",
            },
            "nccl_internode_allreduce_busbw_GBps": {
                "value": internode_gate,
                "comparator": ">=",
                "unit": "GB/s",
                "evidence_class": "GATE",
            },
            "nccl_repeat_cv_max": {
                "value": ASSUMPTION_NCCL_MAX_CV,
                "comparator": "<=",
                "unit": "fraction",
                "evidence_class": "GATE",
            },
        },
    }


def _n(value: float, digits: int = 2) -> str:
    return f"{value:,.{digits}f}"


def render_markdown(model: dict) -> str:
    cluster = model["cluster"]
    storage = model["storage"]
    power = model["power"]
    gates = model["gates"]
    lines = [
        "# Sizing worksheet",
        "",
        "Generated by `calc/size_factory.py`. Re-run the script after changing an assumption.",
        "This worksheet contains SPEC, ASSUMPTION, DERIVED, and GATE figures only.",
        "",
        "## Cluster",
        "",
        f"- Nodes: {cluster['nodes']} (ASSUMPTION)",
        f"- GPUs: {cluster['gpus']} (DERIVED)",
        f"- HBM3: {_n(cluster['hbm3_GB'], 0)} GB (DERIVED from 80 GB SPEC × GPU count)",
        f"- Aggregate HBM bandwidth: {_n(cluster['hbm_bandwidth_TBps'], 1)} TB/s (DERIVED from 3.35 TB/s SPEC)",
        f"- FP8 sparse: {_n(cluster['fp8_sparse_PFLOPS'], 3)} PFLOPS (DERIVED; sparsity figures are SPEC)",
        f"- FP8 dense: {_n(cluster['fp8_dense_PFLOPS'], 3)} PFLOPS (DERIVED, half of the sparse figure)",
        f"- FP64: {_n(cluster['fp64_TFLOPS'], 0)} TFLOPS (DERIVED)",
        f"- NVLink per GPU: {_n(cluster['nvlink_total_GBps_per_gpu'], 0)} GB/s total (SPEC); {_n(cluster['nvlink_unidirectional_GBps_per_gpu'], 0)} GB/s one direction (DERIVED)",
        "",
        "## Storage",
        "",
        f"- 70B-class checkpoint: {_n(storage['checkpoint_medium_TB'], 2)} TB (DERIVED, 14 bytes/parameter ASSUMPTION)",
        f"- 405B-class checkpoint: {_n(storage['checkpoint_large_TB'], 2)} TB (DERIVED)",
        f"- Retained checkpoints: {_n(storage['checkpoint_retained_TB'], 2)} TB (DERIVED)",
        f"- Working set: {_n(storage['working_set_TB'], 2)} TB (DERIVED)",
        f"- Minimum usable capacity: {_n(storage['usable_minimum_TB'], 2)} TB (DERIVED, 20% free-space ASSUMPTION)",
        f"- Stripe groups of 8+2 × {_n(storage['drive_TB'], 2)} TB: {storage['stripes']} (DERIVED)",
        f"- Installed drives including {storage['spare_drives']} hot spares: {storage['installed_drives']} (DERIVED)",
        f"- Usable capacity after erasure coding: {_n(storage['usable_installed_TB'], 2)} TB (DERIVED)",
        f"- Storable after the free-space reserve: {_n(storage['storable_after_free_space_TB'], 2)} TB (DERIVED)",
        f"- Imaging read model: {_n(storage['imaging_read_GBps'], 2)} GB/s (DERIVED)",
        f"- Per-GPU read model: {_n(storage['per_gpu_read_model_GBps'], 2)} GB/s (DERIVED)",
        f"- One 405B checkpoint in 300 s: {_n(storage['single_large_checkpoint_write_GBps'], 2)} GB/s (DERIVED)",
        f"- Two concurrent 405B checkpoints: {_n(storage['concurrent_checkpoint_write_GBps'], 2)} GB/s (DERIVED)",
        f"- Compute-to-storage line rate: {_n(storage['attachment_line_rate_GBps'], 2)} GB/s (DERIVED)",
        f"- Goodput at the 0.70 factor: {_n(storage['attachment_goodput_GBps'], 2)} GB/s (DERIVED)",
        f"- Node-local RAID 0 cache, all nodes: {_n(storage['local_cache_TB_raid0'], 2)} TB (DERIVED from SPEC drive sizes)",
        f"- Storage planning power: {_n(storage['planning_epp_W'], 0)} W (DERIVED from drive-power ASSUMPTIONS)",
        "",
        "## Power, heat, and airflow",
        "",
        f"- Compute nameplate: {_n(power['compute_epp_W'] / 1000, 1)} kW (DERIVED from 10.2 kW SPEC)",
        f"- InfiniBand switches at active-cable maximum: {_n(power['infiniband_epp_W'] / 1000, 2)} kW (DERIVED)",
        f"- In-band Ethernet at SuperPOD EPP: {_n(power['inband_epp_W'] / 1000, 2)} kW (DERIVED)",
        f"- Out-of-band switches: {_n(power['oob_epp_W'] / 1000, 2)} kW (DERIVED)",
        f"- Management servers: {_n(power['management_epp_W'] / 1000, 2)} kW (DERIVED)",
        f"- Storage estimate: {_n(power['storage_epp_W'] / 1000, 2)} kW (DERIVED)",
        f"- Pod planning total: {_n(power['pod_epp_W'] / 1000, 2)} kW (DERIVED)",
        f"- Compute racks at 2 DGX each: {power['compute_racks']} × {_n(power['compute_rack_epp_W'] / 1000, 1)} kW (DERIVED)",
        f"- Each of 3 compute-rack power paths: at least {_n(power['compute_path_minimum_W'] / 1000, 1)} kW (DERIVED from NVIDIA 50% path rule)",
        f"- Support-rack feed, traditional 2N, each feed: {_n(power['support_rack_feed_minimum_W'] / 1000, 2)} kW (DERIVED)",
        f"- DGX heat, planning guide: {_n(power['dgx_heat_planning_guide_BTU_h'], 0)} BTU/h (DERIVED × SPEC 34,804)",
        f"- DGX heat, user guide: {_n(power['dgx_heat_user_guide_BTU_h'], 0)} BTU/h (DERIVED × SPEC 38,557)",
        f"- Cooling plan, higher DGX figure plus support gear: {_n(power['cooling_plan_BTU_h'], 0)} BTU/h, {_n(power['cooling_plan_tons'], 2)} refrigeration tons (DERIVED)",
        f"- Facility airflow at 157 ft³/min per kW: {_n(power['facility_airflow_CFM'], 0)} CFM (DERIVED)",
        f"- Sum of DGX user-guide airflow: {_n(power['dgx_nameplate_airflow_CFM'], 0)} CFM (DERIVED)",
        f"- Combined DGX weight: {_n(power['server_weight_kg'], 2)} kg (DERIVED)",
        "",
        "## Acceptance gates",
        "",
        "| Gate | Comparator | Value | Unit |",
        "| --- | --- | --- | --- |",
    ]
    for name, gate in gates.items():
        lines.append(
            f"| `{name}` | {gate['comparator']} | {gate['value']} | {gate['unit']} |"
        )
    lines.extend(
        [
            "",
            "The intra-node NCCL gate is rounded to 350 GB/s, above 0.75 × 450 GB/s.",
            "The inter-node NCCL gate is 0.70 × 50 GB/s.",
            "The storage gates are the imaging/per-GPU read model and the dual-checkpoint write model.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--report",
        type=Path,
        default=Path(__file__).with_name("sizing_report.md"),
    )
    parser.add_argument(
        "--json",
        type=Path,
        default=Path(__file__).with_name("sizing_report.json"),
    )
    args = parser.parse_args()
    model = build_model()
    args.report.write_text(render_markdown(model), encoding="utf-8", newline="\n")
    args.json.write_text(json.dumps(model, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Wrote {args.report}")
    print(f"Wrote {args.json}")


if __name__ == "__main__":
    main()
