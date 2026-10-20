# Parallel storage

The filesystem is sized from the design workloads. Bandwidth and capacity below are `DERIVED` unless marked otherwise. The Python implementation is `calc/size_factory.py`. Units are decimal (powers of 10).

## Workloads

### W1 — checkpoint writes

Mixed-precision Adam state is counted as 14 bytes per parameter (`ASSUMPTION`):

| Component | Bytes per parameter |
| --- | --- |
| FP32 master weights | 4 |
| FP32 Adam first moment | 4 |
| FP32 Adam second moment | 4 |
| BF16 replica | 2 |

| Model class | Parameters (`ASSUMPTION`) | Checkpoint |
| --- | --- | --- |
| Medium | 70 × 10^9 | 0.98 TB |
| Large | 405 × 10^9 | 5.67 TB |

Retention (`ASSUMPTION`): 2 large experiments × 6 checkpoints, plus 6 medium experiments × 8 checkpoints.

```text
retained = 2 × 6 × 5.67 TB + 6 × 8 × 0.98 TB = 115.08 TB
```

The checkpoint window is 300 s (`ASSUMPTION`), so one large checkpoint requires 5.67 TB / 300 s = 18.9 GB/s. Two overlapping large checkpoints require 37.8 GB/s. That overlapping case is the write gate (`GATE`).

### W2 — training reads

Two read models are calculated. The gate uses the larger one.

Imaging-style global batch (`ASSUMPTION`): 64 samples × 256 MB, delivered in 0.4 s.

```text
64 × 256,000,000 / 0.4 = 40.96 GB/s
```

Per-GPU planning factor (`ASSUMPTION`): 1.5 GB/s × 32 GPUs = 48.0 GB/s.

Read gate: 48.0 GB/s (`GATE`).

### W3 — everything else on disk

| Item | Size | Evidence |
| --- | --- | --- |
| Active corpora (text, imaging, embeddings) | 250 TB | `ASSUMPTION` |
| Logs, evaluation sets, home directories | 40 TB | `ASSUMPTION` |
| Working set, including checkpoints | 405.08 TB | `DERIVED` |

Batch inference is not the sizing driver. A 405B FP8 weight set is 405 GB (`DERIVED`) and is cached in HBM3 after the first read.

## Capacity layout

Free-space policy (`ASSUMPTION`): 20% of filesystem usable capacity stays empty.

```text
usable minimum = 405.08 / 0.80 = 506.35 TB
```

Erasure coding (`ASSUMPTION`): 8 data + 2 parity, efficiency 0.80.

```text
raw minimum = 506.35 / 0.80 = 632.94 TB
```

Procurement rounds up to whole stripes of 10 × 15.36 TB drives (`ASSUMPTION` of the drive capacity, a common enterprise NVMe size, not a named SKU).

```text
stripe raw = 10 × 15.36 TB = 153.6 TB
stripes    = ceil(632.94 / 153.6) = 5
data+parity raw installed = 768 TB
usable installed          = 768 × 0.80 = 614.40 TB
storable at 20% free      = 614.40 × 0.80 = 491.52 TB
```

491.52 TB of storable data is above the 405.08 TB working set, so the reserve still holds after the data is loaded. The installed usable capacity, 614.40 TB, is above the 506.35 TB minimum because five stripes are the next whole step past 4.12 stripes. Hot spares: one per stripe, 5 drives (`ASSUMPTION`). Installed population: 55 drives, 844.8 TB of raw media including spares (`DERIVED`).

Rebuild of one 15.36 TB drive is an operations measurement. The handoff records the rebuild duration after a planned pull. No duration is claimed in advance.

## Network attachment

BasePOD cables two Ethernet ports per DGX into the in-band fabric. This reference runs those ports at 100GbE (`ASSUMPTION` aligned with the BasePOD 100GbE cable bill).

```text
line rate = 4 nodes × 2 ports × 100 Gb/s / 8 = 100 GB/s
goodput   = 100 × 0.70 = 70 GB/s
```

The 0.70 factor is an `ASSUMPTION` about parallel-filesystem efficiency on large sequential I/O. It is not a vendor guarantee. 70 GB/s sits above both the 48.0 GB/s read gate and the 37.8 GB/s write gate, which is why 100GbE is the baseline instead of 400GbE. If a measured run misses a gate, the remediation order is: confirm `O_DIRECT` and stripe alignment, then add storage targets, then recable the dual-port ConnectX-7 interfaces at 200GbE or 400GbE. The NICs are specified up to 400GbE (`SPEC` capability).

The storage NICs on each node terminate on different SN4600C switches. The filesystem presents at least one path on each switch. A single switch failure keeps the filesystem mounted.

## Enclosure

`ASSUMPTION`: one dual-controller NVMe enclosure, drives in five 8+2 stripes, controllers and power supplies redundant, data paths multipathed. Drive failure inside a stripe is a protected event. Loss of the enclosure chassis is an accepted residual risk and is named in the handoff. A second enclosure, or a replication target, is a site option and adds power, rack, and networking that are outside the 2.70 kW storage estimate.

## Power estimate for the enclosure

```text
55 drives × 20 W + 1,600 W chassis overhead = 2,700 W
```

Both the 20 W and the 1,600 W are `ASSUMPTION`. Before construction, this 2.70 kW estimate is replaced by the selected product's expected peak power, and `calc/size_factory.py` is updated so the pod total moves with it. The SuperPOD planning table's 2,880 / 3,600 W storage column is a different, unspecified array (`SPEC` column with model "varies") and is not used as this pod's storage nameplate.

## Local cache is not this filesystem

Each DGX system has 30.72 TB of RAID 0 NVMe (`DERIVED` from 8 × 3.84 TB `SPEC`). The pod has 122.88 TB of that scratch. It is useful for staging a single checkpoint or for dataloader shuffle files. It is not redundant, and it is not counted in the 614.40 TB usable figure.

## SuperPOD 40 GB/s per node is a different design

NVIDIA's DGX H100 SuperPOD storage architecture, read on 2026-10-19, lists a Best-tier single-node target of 40 GB/s read and 20 GB/s write, and it says storage-fabric I/O per node must exceed 40 GB/s. The same documents describe Good / Better / Best single-node reads of 4 / 8 / 40 GB/s. Sources:

- [Storage architecture](https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-h100/latest/storage-architecture.html)
- [SuperPOD components](https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-h100/latest/dgx-superpod-components.html)

That 40 GB/s figure is a SuperPOD-scale design goal for a storage InfiniBand fabric. It is not a measured result, and it is not a guaranteed result for this four-node Ethernet-attached pod. Four nodes at 40 GB/s would be 160 GB/s of read, above this pod's 100 GB/s compute-side line rate. This pod's gates stay 48.0 GB/s aggregate read and 37.8 GB/s aggregate write, about 12 GB/s per node of read, between the SuperPOD Better and Best columns. ADR-004 records the choice. A one-node `fio` run is not compared with 40 GB/s.

## Gates the filesystem must meet

| Check | Gate | Class |
| --- | --- | --- |
| IOR sequential read, `O_DIRECT`, aggregate | ≥ 48.0 GB/s | `GATE` |
| IOR sequential write, `O_DIRECT`, aggregate, with fsync | ≥ 37.8 GB/s | `GATE` |
| Metadata (mdtest create) | Record the result and review it | No numeric gate. The design workloads are bandwidth-heavy. |
| Checksum round trip of a checkpoint-sized file | Byte-identical readback | Procedure gate |

Procedure: [`acceptance/storage/ior_acceptance.sh`](../acceptance/storage/ior_acceptance.sh) and [`acceptance-plan.md`](acceptance-plan.md).
