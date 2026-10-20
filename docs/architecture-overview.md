# Architecture overview

Proposed four-node NVIDIA DGX H100 pod for batch training and for private inference. Thirty-two H100 SXM GPUs, 2,560 GB of HBM3, NVLink inside each server, NDR InfiniBand between servers, and a separate Ethernet path to a shared filesystem. The design is fully specified. It has not been built in this repository, and it has not been measured.

Read [tested-versus-proposed.md](tested-versus-proposed.md) before treating any figure as a benchmark. DGX specifications are cited so the design can be priced and cabled. They are not Supermicro results, and they are not results of this project.

| Topic | Where to go |
| --- | --- |
| Why 32 GPUs, and what was rejected | [ADR-001](architecture-decisions/ADR-001-thirty-two-gpus.md) |
| Why NVLink plus NDR | [ADR-002](architecture-decisions/ADR-002-nvlink-and-ndr.md) |
| Why two QM9700 switches | [ADR-003](architecture-decisions/ADR-003-two-switch-fabric.md) |
| Why the storage gate is not 40 GB/s per node | [ADR-004](architecture-decisions/ADR-004-storage-target.md) |
| Why two systems per rack, and why two schedulers | [ADR-005](architecture-decisions/ADR-005-rack-and-scheduler.md) |
| Node and rack narrative | [architecture.md](architecture.md) |
| Customer requirements this design answers | [customer-requirements.md](customer-requirements.md) |
| Diagrams | [../diagrams/](../diagrams/) |

Slurm owns exclusive GPU training, the NCCL acceptance job, and burn-in. Kubernetes owns a private inference namespace on nodes that are not in the Slurm partition at the same time. A node moves between those pools only inside a change window, and it repeats the intra-node NCCL gate before it returns to Slurm.

Growing past four nodes invalidates the two-switch fabric, the storage attachment, and the 51.49 kW facility number. That growth is a new design, not a silent addition of a fifth server.
