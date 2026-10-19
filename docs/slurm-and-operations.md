# Slurm and day-to-day operation

Slurm is the batch scheduler for this reference (`ASSUMPTION`). Example files under `acceptance/slurm/` are templates. Hostnames, the accounting database password, and the Munge key are installed on the cluster and are not stored in this repository.

## Control plane

| Node | Role | Count |
| --- | --- | --- |
| `slurm-a`, `slurm-b` | `slurmctld` in high-availability mode, `slurmdbd` primary and backup | 2 |
| `login-1` | Login, lightweight compiles, no GPUs in the default layout | 1 |

A site that uses NVIDIA Base Command Manager follows NVIDIA's five-server control plane instead of this three-server layout. That deviation is recorded in [`deviations.md`](deviations.md), and the extra servers' nameplate power is added to the support rack before sign-off.

State is saved through `StateSaveLocation` on storage that both controllers mount. The accounting database is backed up on the same schedule as the home directories.

## Node and GRES model

Each DGX system is one Slurm node with eight H100 GPUs.

```text
NodeName=dgx0[1-4] CPUs=112 RealMemory=2000000 Gres=gpu:h100:8 Feature=h100,sxm,ndr
```

`CPUs=112` matches 2 × 56 cores (`SPEC`). `RealMemory` is set from the megabytes MemTotal actually reports at install, because the 2 TB `SPEC` and the kernel's visible memory differ by firmware reservations. The template uses 2,000,000 MB as a placeholder (`ASSUMPTION` to be replaced).

GRES configuration binds each GPU index to its CPUs and, where the topology supports it, to the nearest compute NIC. A wrong bind shows up as an intra-node NCCL result that misses the 350 GB/s gate, so the GRES file is part of acceptance, not a cosmetic extra.

## Partition and QoS

| Name | Purpose | Limit (`ASSUMPTION`) |
| --- | --- | --- |
| `h100` | Default training and acceptance | 3 days |
| `h100-long` | Approved multi-day runs | 10 days, one job per user |
| `h100-smoke` | Acceptance and health jobs | 2 hours, higher priority |

`SelectType=select/cons_tres` with core and memory tracking. GPUs are not oversubscribed. MPS is off in the acceptance profile so a cgroup test can prove that one job's process list does not include another job's GPU devices.

## Prologue health

The prologue runs `acceptance/health/gpu_health_check.sh` in its short mode (inventory, ECC, throttle flags). A node that fails is drained with reason `gpu-health` before the user process starts. Full DCGM level 3 stays in the acceptance window and in a weekly maintenance reservation; it is too long for every job prologue (`ASSUMPTION`).

## Job shapes the scheduler must accept

| Job | What acceptance looks for |
| --- | --- |
| 4 nodes, 8 tasks per node, 8 GPUs per node, exclusive | Starts, prints a rank-to-GPU map, exits 0 |
| Two simultaneous single-node jobs, 4 GPUs each, on different nodes | Both run, each sees only its own GPUs under the cgroup device list |
| 4-node job submitted while one node is drained | Stays pending, then runs after `undrain`, or rejects cleanly if a deadline is set |
| Job cancelled with `scancel` | GPUs return to idle and the accounting record shows a cancelled state |
| Rank process killed inside a 4-node job | Job reaches a non-zero terminal state inside the configured kill wait. It does not remain `RUNNING` with a silent missing rank. |

Example batch script: [`acceptance/nccl/slurm_nccl.sbatch`](../acceptance/nccl/slurm_nccl.sbatch).

## Accounting and fair share

`slurmdbd` is mandatory before handoff. A pod without accounting cannot show who held the GPUs during an incident. Fair-share weights can wait until there is more than one project. The handoff requires that every acceptance job appears in `sacct` with elapsed time, exit code, and allocated GPU count.

## Observability

Minimum signals, all retained for the burn-in window and then under the site's normal retention:

- DCGM exporter: GPU utilization, temperature, power, ECC, Xid, NVLink errors
- Slurm: queue depth, node state, job exit codes
- InfiniBand port counters on both QM9700 switches
- Filesystem throughput and latency
- PDU outlet power, compared with the 10.2 kW chassis nameplate
- BMC Redfish thermal and power readings

Alert on uncorrectable ECC, a new Xid in NVIDIA's fatal set, an NVLink error counter that increments during an otherwise idle hour, a node drain, a filesystem that is not mounted on all four nodes, and a chassis whose inlet temperature leaves the 5–30 °C `SPEC` band.

## Change control after handoff

Firmware, driver, NCCL, MOFED, and Slurm upgrades are applied to one node first. The intra-node NCCL gate and the GPU health check are repeated on that node before the other three move. A four-node collective is repeated after the set is uniform. Results of those repeats are `MEASURED` records.
