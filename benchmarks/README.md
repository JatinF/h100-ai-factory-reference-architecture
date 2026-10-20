# Benchmarks

Nothing in this directory is a measurement of the proposed pod.

| Path | What it is | Evidence class |
| --- | --- | --- |
| [nccl/](nccl/) | Pointer to the NCCL acceptance scripts and the example table | Procedures, plus one `EXAMPLE` fixture |
| [gpu-health/](gpu-health/) | Pointer to the DCGM and `nvidia-smi` script | Procedure |
| [storage/](storage/) | `fio` checkpoint shape. The aggregate gate stays IOR. | Procedure |
| [synthetic-imaging/](synthetic-imaging/) | Geometric phantom with no patient fields | `EXAMPLE` |
| [workload-results/](workload-results/) | Register of future runs | Empty |

A DGX specification quoted in `docs/` is not filed here. A Supermicro chassis gets a register row only after a run on that serial. The rule is [../docs/tested-versus-proposed.md](../docs/tested-versus-proposed.md).
