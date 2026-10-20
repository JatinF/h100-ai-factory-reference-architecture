# Acceptance tooling

These scripts implement the procedures in [`docs/acceptance-plan.md`](../docs/acceptance-plan.md). They are written for a Linux cluster with Slurm, NVIDIA drivers, `nccl-tests`, and IOR installed.

They do not ship results. A run on the pod is stored under `results/runs/` by the operator and classified as `MEASURED` only when the ledger fields in the acceptance plan are filled in.

| Path | Purpose |
| --- | --- |
| `nccl/run_nccl_suite.sh` | Intra-node and four-node NCCL all-reduce, five samples, gate check |
| `nccl/parse_nccl.py` | Reads in-place bus bandwidth from `nccl-tests` text |
| `nccl/fixtures/` | Synthetic parser input, marked `EXAMPLE` |
| `nccl/slurm_nccl.sbatch` | Batch wrapper |
| `slurm/*.example` | Controller templates, no secrets |
| `health/gpu_health_check.sh` | Local GPU inventory; DCGM level 3 only with `RUN_DCGM_DIAG=yes` |
| `storage/ior_acceptance.sh` | `O_DIRECT` IOR against the JSON gates |
| `fault/` | Drain and rank-loss cases. Require `CONFIRM_FAULT_INJECTION=yes` |
| `handoff/firmware_manifest.template.csv` | Blank manifest |
| `go_nogo.py` | Writes `go-nogo-report.md` from filed evidence. The published decision is NO-GO. |
| `acceptance-matrix.md` | The nine acceptance rows, all not yet executed |
| `signoff-template.md` | Customer page. GO is unchecked. |

From this directory's parent, the parser unit test is:

```bash
python -m unittest discover -s acceptance/nccl -t acceptance/nccl
```
