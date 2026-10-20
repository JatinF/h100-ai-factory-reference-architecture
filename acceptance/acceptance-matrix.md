# Production acceptance matrix

Every row starts as **NOT-YET-EXECUTED**. A cell becomes `MEASURED` only when the log names the vendor, the chassis, the serial, the software manifest, the UTC start, the operator, and the gate, and the raw log is stored. An example fixture in this repository is `EXAMPLE` and does not fill a cell.

DGX specifications are not evidence in this matrix. A Supermicro chassis does not inherit a DGX row. The chassis under test is written on the sign-off, and the tests are repeated on that chassis. See [../docs/tested-versus-proposed.md](../docs/tested-versus-proposed.md).

NVIDIA's standalone [NCCL Tests](https://github.com/NVIDIA/nccl-tests) exercise multi-node communication. DCGM diagnostics, including DCGM's NCCL plugin, are single-node. Both are required. Neither replaces the other.

The SuperPOD storage documents use 40 GB/s per node as a high-performance reference target for a larger fabric. That number is not the pass line below. The pass line is the aggregate gate from `calc/size_factory.py`: 48.0 GB/s read and 37.8 GB/s write across four nodes.

| Test | Tool | Acceptance evidence | Gate | Status |
| --- | --- | --- | --- | --- |
| GPU health | NVIDIA DCGM diagnostics, `nvidia-smi` | Diagnostics pass. No unresolved critical errors. Eight GPUs visible on each node. Uncorrected ECC volatile total is zero or N/A. | `acceptance/health/gpu_health_check.sh` with `RUN_DCGM_DIAG=yes` and `dcgmi diag -r 3` | NOT-YET-EXECUTED |
| NVLink and PCIe | DCGM, `nvbandwidth` | Topology matches the approved HGX baseline. Measured copy bandwidth is recorded against that baseline. | One node at a time. This does not certify InfiniBand. | NOT-YET-EXECUTED |
| Multi-node fabric | NCCL Tests, MPI or Slurm | All-reduce completes with `#wrong` equal to zero across 32 GPUs. | Intra-node bus bandwidth ≥ 350 GB/s on every node. Inter-node bus bandwidth ≥ 35.0 GB/s. Five repetitions. Worst sample passes. Coefficient of variation ≤ 0.05. Also run all-gather, reduce-scatter, and all-to-all once with no numeric gate. | NOT-YET-EXECUTED |
| GPU stress | DCGM diagnostics level 3 | Sustained load without an unresolved critical error and without thermal slowdown left active at the end of the run. | Level 3 is the acceptance and weekly diagnostic, not the prologue of every job. | NOT-YET-EXECUTED |
| Storage | `fio`, IOR | Read and write throughput and a checkpoint read-back meet the workload gates. | IOR `O_DIRECT`, four nodes: read ≥ 48.0 GB/s, write ≥ 37.8 GB/s. `fio` is a single-client checkpoint shape and is not compared with 40 GB/s or with the aggregate gate. | NOT-YET-EXECUTED |
| Scheduling | Slurm | A 32-GPU exclusive job is allocated, cgroup-isolated from a second account, visible in accounting, and returns all eight GPUs on every node when it ends or is cancelled. | `docs/slurm-and-operations.md` | NOT-YET-EXECUTED |
| Fault tolerance | Controlled node and fabric failure | Recovery behavior is documented and finishes inside the agreed bound. | Cases in [fault-injection-plan.md](fault-injection-plan.md). A hang past the Slurm kill wait fails the row. | NOT-YET-EXECUTED |
| Security | Policy and access tests | An unauthorized call is denied, and the denial appears in an audit stream. | No shared login. Inference namespace denies egress. A real patient record is not the test payload. | NOT-YET-EXECUTED |
| Handoff | Runbook and acceptance report | Named operator, links to the logs above, approvals, and a rollback plan. | [signoff-template.md](signoff-template.md). The published decision is NO-GO until these links exist. | NOT-YET-EXECUTED |

## How a row is filled

1. Run the procedure on the chassis named in the sign-off.
2. Store the raw log under `benchmarks/workload-results/runs/<utc>/`.
3. Add one register row with evidence class `MEASURED`.
4. Write pass or fail in the sign-off. A miss stays visible. It is not edited into a pass.

Scripts refuse to invent a result when `srun`, `ior`, `fio`, or `nvidia-smi` is absent.
