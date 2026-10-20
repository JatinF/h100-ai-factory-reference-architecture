# ADR-001 — A 32-GPU pod, not a single node and not a SuperPOD

- Status: accepted for this reference
- Evidence: `DERIVED` fit math, `ASSUMPTION` workload set

## Context

The design workloads are a 70B mixed-precision fine-tune, a 405B checkpoint and offload case, and private clinical inference. One DGX H100 has 640 GB of HBM3. The pod math is in `calc/size_factory.py`.

## Decision

Build the first unit as four 8-GPU nodes, 32 H100 SXM GPUs, 2,560 GB of HBM3.

## Alternatives considered

| Alternative | Why it was not selected |
| --- | --- |
| One 8-GPU node | A 405B BF16 weight set is 810 GB and does not fit in 640 GB. A 405B Adam state does not fit in one node of host memory either. |
| Two nodes, 16 GPUs | 1,280 GB of HBM3 still holds the 810 GB weight set with little room for KV cache and activations. Inter-node software would be required without the operational pattern of a four-node pod. |
| One SuperPOD scalable unit, 31 or 32 DGX systems | That is NVIDIA's building block for a different problem. It is 248-plus GPUs, a leaf-spine fabric, and a separate storage InfiniBand network. It is the growth path, not the first unit. |
| PCIe H100 or H100 NVL pairs | Different memory, NVLink width, and power. The 640 GB-per-node figure in the brief is the SXM 8-GPU baseboard. |

## Consequences

- Inter-node communication is required for any job larger than eight GPUs.
- A 70B Adam state (0.98 TB) fits in aggregate HBM3 at about 30.6 GB per GPU.
- A 405B Adam state (5.67 TB) does not fit in 2,560 GB even when sharded. The design uses host-memory offload, 1.42 TB on each node's 2 TB, and still writes the full checkpoint to the filesystem.
- Growing past four nodes invalidates the two-switch fabric, the storage attachment, and the 51.49 kW planning total.
