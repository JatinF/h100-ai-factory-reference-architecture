# Sizing worksheet

Re-run the script after changing an assumption.
This worksheet contains SPEC, ASSUMPTION, DERIVED, and GATE figures only.

## Cluster

- Nodes: 4 (ASSUMPTION)
- GPUs: 32 (DERIVED)
- HBM3: 2,560 GB (DERIVED from 80 GB SPEC × GPU count)
- Aggregate HBM bandwidth: 107.2 TB/s (DERIVED from 3.35 TB/s SPEC)
- FP8 sparse: 126.656 PFLOPS (DERIVED; sparsity figures are SPEC)
- FP8 dense: 63.328 PFLOPS (DERIVED, half of the sparse figure)
- FP64: 1,088 TFLOPS (DERIVED)
- NVLink per GPU: 900 GB/s total (SPEC); 450 GB/s one direction (DERIVED)

## Storage

- 70B-class checkpoint: 0.98 TB (DERIVED, 14 bytes/parameter ASSUMPTION)
- 405B-class checkpoint: 5.67 TB (DERIVED)
- Retained checkpoints: 115.08 TB (DERIVED)
- Working set: 405.08 TB (DERIVED)
- Minimum usable capacity: 506.35 TB (DERIVED, 20% free-space ASSUMPTION)
- Stripe groups of 8+2 × 15.36 TB: 5 (DERIVED)
- Installed drives including 5 hot spares: 55 (DERIVED)
- Usable capacity after erasure coding: 614.40 TB (DERIVED)
- Storable after the free-space reserve: 491.52 TB (DERIVED)
- Imaging read model: 40.96 GB/s (DERIVED)
- Per-GPU read model: 48.00 GB/s (DERIVED)
- One 405B checkpoint in 300 s: 18.90 GB/s (DERIVED)
- Two concurrent 405B checkpoints: 37.80 GB/s (DERIVED)
- Compute-to-storage line rate: 100.00 GB/s (DERIVED)
- Goodput at the 0.70 factor: 70.00 GB/s (DERIVED)
- Node-local RAID 0 cache, all nodes: 122.88 TB (DERIVED from SPEC drive sizes)
- Storage planning power: 2,700 W (DERIVED from drive-power ASSUMPTIONS)

## Power, heat, and airflow

- Compute nameplate: 40.8 kW (DERIVED from 10.2 kW SPEC)
- InfiniBand switches at active-cable maximum: 3.44 kW (DERIVED)
- In-band Ethernet at SuperPOD EPP: 1.64 kW (DERIVED)
- Out-of-band switches: 0.27 kW (DERIVED)
- Management servers: 2.64 kW (DERIVED)
- Storage estimate: 2.70 kW (DERIVED)
- Pod planning total: 51.49 kW (DERIVED)
- Compute racks at 2 DGX each: 2 × 20.4 kW (DERIVED)
- Each of 3 compute-rack power paths: at least 10.2 kW (DERIVED from NVIDIA 50% path rule)
- Support-rack feed, traditional 2N, each feed: 10.69 kW (DERIVED)
- DGX heat, planning guide: 139,216 BTU/h (DERIVED × SPEC 34,804)
- DGX heat, user guide: 154,228 BTU/h (DERIVED × SPEC 38,557)
- Cooling plan, higher DGX figure plus support gear: 190,704 BTU/h, 15.89 refrigeration tons (DERIVED)
- Facility airflow at 157 ft³/min per kW: 8,084 CFM (DERIVED)
- Sum of DGX user-guide airflow: 4,420 CFM (DERIVED)
- Combined DGX weight: 521.80 kg (DERIVED)

## Acceptance gates

| Gate | Comparator | Value | Unit |
| --- | --- | --- | --- |
| `gpu_count` | == | 32 | GPUs |
| `storage_read_GBps` | >= | 48.0 | GB/s |
| `storage_write_GBps` | >= | 37.8 | GB/s |
| `nccl_intranode_allreduce_busbw_GBps` | >= | 350 | GB/s |
| `nccl_internode_allreduce_busbw_GBps` | >= | 35.0 | GB/s |
| `nccl_repeat_cv_max` | <= | 0.05 | fraction |

The intra-node NCCL gate is rounded to 350 GB/s, above 0.75 × 450 GB/s.
The inter-node NCCL gate is 0.70 × 50 GB/s.
The storage gates are the imaging/per-GPU read model and the dual-checkpoint write model.
