# Architecture decision records

| ADR | Decision |
| --- | --- |
| [ADR-001](ADR-001-thirty-two-gpus.md) | Four nodes, 32 H100 GPUs, because of model fit |
| [ADR-002](ADR-002-nvlink-and-ndr.md) | NVLink inside the node, NDR InfiniBand between nodes |
| [ADR-003](ADR-003-two-switch-fabric.md) | Two QM9700 planes; cross-plane oversubscription is an open cable item |
| [ADR-004](ADR-004-storage-target.md) | Workload gates, not the SuperPOD 40 GB/s per-node goal |
| [ADR-005](ADR-005-rack-and-scheduler.md) | 20.4 kW racks; Slurm for training; Kubernetes for private inference |

The evidence boundary for all of these records is [tested versus proposed](../tested-versus-proposed.md). None of the decisions record a measurement.
