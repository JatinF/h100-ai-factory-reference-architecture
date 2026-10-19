# Architecture

## Scope

The reference pod is four NVIDIA DGX H100 systems (`ASSUMPTION`). Each system carries eight H100 SXM GPUs and 640 GB of HBM3 (`SPEC`: 8 × 80 GB). The pod therefore has 32 GPUs and 2,560 GB of HBM3 (`DERIVED`).

An OEM server built on the same HGX H100 8-GPU baseboard can replace a DGX system only after its power, airflow, NIC placement, and GPU-to-NIC affinity are written into the as-built bill and the acceptance gates are run again. The worksheet's 10.2 kW and 1,105 CFM figures are DGX H100 figures (`SPEC`). They do not automatically transfer to another chassis.

The pod is a scale unit for one rack row, not a DGX SuperPOD. A SuperPOD scalable unit is up to 32 DGX H100 systems. Growing past four nodes means a new leaf-spine design, new cable lengths, and a new storage attachment calculation.

## Three networks

NVIDIA's BasePOD description separates the pod into a compute InfiniBand network, an Ethernet network for storage and in-band management, and an out-of-band management network. This reference keeps that split.

| Network | Role | Attachment per DGX | Switching |
| --- | --- | --- | --- |
| `computenet` | NCCL and other GPU-to-GPU traffic across nodes | 8 × NDR 400 Gb/s, ConnectX-7, four OSFP cages (`SPEC`) | 2 × QM9700 (`SPEC` bill for 4 nodes) |
| `managementnet` | Parallel filesystem and in-band administration | 2 × 100GbE, bonded, one port on each dual-port ConnectX-7 (`ASSUMPTION` of the BasePOD port choice) | 2 × SN4600C |
| `oobmanagementnet` | BMC, PDU, switch management | 1GbE BMC (`SPEC`) | 2 × SN2201 (`ASSUMPTION`, see deviations) |

Intra-node GPU traffic stays on NVLink. It does not cross the InfiniBand NICs. A correct NCCL topology file shows NVLink first inside the node and InfiniBand only for inter-node ranks.

## Node logical view

```text
+------------------------------------------------------------------+
| DGX H100                                                         |
|  2 x Xeon Platinum 8480C          2 TB DDR5                      |
|  +------------------------------------------------------------+  |
|  | 8 x H100 SXM 80 GB                                         |  |
|  | 4 x NVSwitch                                               |  |
|  | NVLink 900 GB/s per GPU                                    |  |
|  +------------------------------------------------------------+  |
|  8 x ConnectX-7 NDR ---- computenet ---- QM9700 pair            |
|  2 x 100GbE ------------ managementnet - SN4600C pair           |
|  BMC 1GbE -------------- oobmanagementnet - SN2201 pair         |
|  8 x 3.84 TB NVMe RAID 0 local cache (ephemeral)                |
|  2 x 1.92 TB NVMe RAID 1 OS                                     |
+------------------------------------------------------------------+
```

CPU, memory, local disk, and NIC counts in that drawing are `SPEC` from the DGX H100 user guide. The bond and the switch pairings are the design.

## Racks

Default facility profile, called Profile A in the facility chapter:

| Rack | Contents | Planning load |
| --- | --- | --- |
| Compute A | DGX 01, DGX 02 | 20.4 kW (`DERIVED`, 2 × 10.2 kW) |
| Compute B | DGX 03, DGX 04 | 20.4 kW |
| Support | 2 × QM9700, 2 × SN4600C, 2 × SN2201, 3 management servers, storage enclosure | 10.69 kW (`DERIVED`) |

Profile B puts all four DGX systems in one 40.8 kW rack. It is allowed only after the facility signs the power-path and cooling gates in [`power-cooling-facility.md`](power-cooling-facility.md). Switches stay in the support rack in both profiles so that a compute-rack rear door is not blocked by a different airflow direction.

## Workload fit

| Workload | State size | Where it fits | Evidence |
| --- | --- | --- | --- |
| 70B mixed-precision Adam | 0.98 TB checkpoint | Sharded across 2,560 GB HBM3 (30.6 GB of state per GPU) | `DERIVED` |
| 405B weights, FP8 inference | 405 GB | Aggregate HBM3, and more than one node | `DERIVED` |
| 405B weights, BF16 inference | 810 GB | Aggregate HBM3, not a single 640 GB node | `DERIVED` |
| 405B mixed-precision Adam | 5.67 TB checkpoint | Larger than 2,560 GB HBM3 even when sharded (about 177 GB of state per 80 GB GPU). Host memory holds the optimizer: 5.67 TB / 4 nodes = 1.42 TB in each 2 TB server | `DERIVED` placement, `ASSUMPTION` that offload is the training method |

The acceptance smoke test for the 405B case is a short offload run that must finish and must leave a checkpoint whose size is in the expected range. That run is future `MEASURED` evidence. This document does not claim it has been executed.

## Software plane

The DGX OS image supplies the GPU driver, NVIDIA System Management, DCGM, the container toolkit, and MOFED (`SPEC` as a stack; versions are recorded at install, not pinned here). Slurm schedules the pod. The parallel filesystem is a dual-controller NVMe system with 8+2 erasure coding; the brand is selected at procurement against the capacity and bandwidth gates.

## Failure domains the design accepts

- Loss of one InfiniBand switch reduces each node from eight NDR links to four. Jobs running at the time fail or hang until Slurm's timeout; the next job runs on the remaining plane at reduced bandwidth. Restoring the switch is an operations action, not a silent failover inside NCCL.
- Loss of one SN4600C keeps storage reachability through the bond.
- Loss of one PSU, or of one of the three power paths, leaves at least four PSUs energized. The DGX service documentation says the system runs at full performance with four healthy PSUs (`SPEC`).
- The storage enclosure chassis is a failure domain. Erasure coding covers drive loss inside a stripe. It does not, by itself, cover loss of the whole enclosure. That residual risk is accepted for this pod size and is written into the handoff.
