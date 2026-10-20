# ADR-004 — Storage sized from this pod's workloads, not from the SuperPOD 40 GB/s target

- Status: accepted for this reference
- Evidence: `SPEC` for the SuperPOD target, `DERIVED` for this pod's gates

## Context

The DGX H100 SuperPOD reference architecture (RA-11333-001) publishes a storage performance table. In the "Best" column, single-node read is 40 GB/s and single-node write is 20 GB/s. The same document says the storage fabric is InfiniBand because I/O per node must exceed 40 GB/s, and that a GPUDirect Storage client should be able to read at over 40 GB/s into GPU memory. Those figures are design goals for a SuperPOD storage fabric. They are not a measured result, and they are not a guarantee for a four-node Ethernet attachment.

Source: [Storage Architecture](https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-h100/latest/storage-architecture.html) and [Key Components](https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-h100/latest/dgx-superpod-components.html). Read 2026-10-19.

## Decision

Set this pod's acceptance gates from its own workload model:

- Read ≥ 48.0 GB/s aggregate (1.5 GB/s × 32 GPUs)
- Write ≥ 37.8 GB/s aggregate (two overlapping 405B checkpoints)

Attach storage on the BasePOD in-band Ethernet, 2 × 100GbE per node. Do not build a second InfiniBand storage fabric in the baseline.

## Comparison

| | SuperPOD "Best" goal (`SPEC` design goal) | This pod (`GATE`) |
| --- | --- | --- |
| Read | 40 GB/s per node | 48.0 GB/s for all four nodes together |
| Write | 20 GB/s per node | 37.8 GB/s for all four nodes together |
| Fabric | Separate NDR storage fabric | 100GbE Ethernet shared with in-band management |
| Per-node line rate | Above 40 GB/s by design | 25 GB/s line rate (2 × 100 Gb/s) |

Four nodes at the SuperPOD "Best" read goal would be 160 GB/s. This pod's compute-side line rate is 100 GB/s and the practical-goodput assumption is 70 GB/s. The SuperPOD goal does not fit on this cable plant. Adopting it means a different design: a storage InfiniBand fabric, more NICs or faster storage ports, and a new power number.

## Alternatives considered

| Alternative | Why it was not selected |
| --- | --- |
| 40 GB/s per node as the acceptance gate | The cable plant cannot carry it. Publishing that gate would guarantee a failed acceptance. |
| Local RAID 0 only | 122.88 TB, no redundancy, and it is the DGX cache specification, not a shared filesystem. |
| Replication instead of 8+2 | Doubles raw capacity for the same usable target. Rebuild semantics differ. 8+2 matches the capacity model already tested in `calc/test_sizing.py`. |

## Consequences

- A buyer who needs SuperPOD-class per-node I/O is not buying this reference as drawn.
- fio on one node will not be compared with 40 GB/s. The aggregate gate is IOR across the pod.
- The 48.0 and 37.8 figures are gates, not measurements, and not Supermicro results.
