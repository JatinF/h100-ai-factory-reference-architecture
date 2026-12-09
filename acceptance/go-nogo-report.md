# Automated GO / NO-GO report

**Decision: NO-GO**

A GO requires a `MEASURED` pass for every row, with vendor, chassis, serial, operator, software manifest, UTC start, and a log file in the repository. Example fixtures do not count.

Measured passes on file: 0 of 9.

| Test | Tool | Status | Why |
| --- | --- | --- | --- |
| GPU health | DCGM diagnostics and nvidia-smi | not-run | No evidence record is filed. |
| NVLink and PCIe | DCGM and nvbandwidth | not-run | No evidence record is filed. |
| Multi-node fabric | NCCL Tests across 32 GPUs | not-run | No evidence record is filed. |
| GPU stress | DCGM diagnostics level 3 | not-run | No evidence record is filed. |
| Storage | IOR aggregate read and write gates | not-run | No evidence record is filed. |
| Scheduling | Slurm allocation, isolation, and recovery | not-run | No evidence record is filed. |
| Fault tolerance | Controlled node and fabric failure | not-run | No evidence record is filed. |
| Security | Denied access and an audit event | not-run | No evidence record is filed. |
| Handoff | Named operator, approvals, and rollback | not-run | No evidence record is filed. |

Regenerate with `python acceptance/go_nogo.py`. Checking GO in `acceptance/signoff-template.md` does not change this report.
