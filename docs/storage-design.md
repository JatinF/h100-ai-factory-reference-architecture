# Storage design

The parallel filesystem is sized from three workload targets: a 70B-class checkpoint, a 405B-class checkpoint, and a large imaging read. The arithmetic lives in [storage.md](storage.md) and `calc/size_factory.py`. This page states the decision a reviewer needs before opening the worksheet.

## What is being accepted

| Quantity | Value | Class |
| --- | --- | --- |
| Aggregate read gate | 48.0 GB/s | `GATE` |
| Aggregate write gate | 37.8 GB/s | `GATE` |
| Usable capacity after 8+2 | 614.40 TB | `DERIVED` |
| Storable while keeping 20% free | 491.52 TB | `DERIVED` |
| Working set the capacity must hold | 405.08 TB | `DERIVED` |
| Compute-to-storage line rate | 100 GB/s | `DERIVED` |
| Goodput used to justify 100GbE | 70 GB/s | `DERIVED` from a 0.70 `ASSUMPTION` |

The read gate is the higher of two models. Sixty-four samples of 256,000,000 bytes inside a 0.4 s budget is 40.96 GB/s. A planning factor of 1.5 GB/s per GPU across 32 GPUs is 48.0 GB/s. The write gate is two concurrent 405B checkpoints, 5.67 TB each, inside a 300 s window: 37.8 GB/s.

506.35 TB is the minimum usable capacity the working set requires after a 20% free-space reserve. 614.40 TB is what five 8+2 stripes of 15.36 TB drives actually provide. 491.52 TB is how much may be stored while 20% of that filesystem stays empty. The installed usable capacity is above the minimum. The free-space rule then limits what operators fill. Those three numbers answer different questions.

Local RAID 0 cache is 30.72 TB per node and 122.88 TB in the pod. It is ephemeral. It is not part of the 614.40 TB.

## The SuperPOD 40 GB/s figure

NVIDIA's DGX H100 SuperPOD storage documents use 40 GB/s per node as a high-performance reference target. The published Good / Better / Best single-node table is 4 / 8 / 40 GB/s read and 2 / 4 / 20 GB/s write, and the architecture text says storage-fabric I/O per node must exceed 40 GB/s. That is a design goal for a SuperPOD storage InfiniBand fabric. It is not a guaranteed result, and it is not a result for this four-node pod.

Four nodes at 40 GB/s read would be 160 GB/s. This pod's compute-side Ethernet line rate is 100 GB/s. Adopting the SuperPOD Best column means a different design: a storage InfiniBand fabric, more or faster ports, and a new power number. ADR-004 records that rejection.

This pod's per-node share of the read gate is 12 GB/s, between the SuperPOD Better column (8 GB/s) and the Best column (40 GB/s). Do not relabel 12 GB/s as 40 GB/s. Do not compare a one-node `fio` run with 40 GB/s. The aggregate gate is IOR with `O_DIRECT`.

Sources, read 2026-10-19:

- [SuperPOD storage architecture](https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-h100/latest/storage-architecture.html)
- [SuperPOD components](https://docs.nvidia.com/dgx-superpod/reference-architecture-scalable-infrastructure-h100/latest/dgx-superpod-components.html)

## Failure domain

Erasure coding 8+2 covers a drive loss inside a stripe. It does not cover loss of the whole enclosure. That residual risk is accepted and named in the handoff. Rebuild duration is a future `MEASURED` row, not a number in this design.
