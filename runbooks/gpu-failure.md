# GPU failure

A DGX H100 is a system. Do not treat an H100 as a card an operator pulls in the aisle. GPU replacement follows the NVIDIA service procedure for that chassis, under the support contract.

## Detect

- Prologue or `acceptance/health/gpu_health_check.sh` reports fewer than eight GPUs, a non-zero uncorrected ECC count, or thermal slowdown left active.
- DCGM level 3 reports a critical error.
- A job dies with an Xid. Record the Xid, the GPU index, the node, and the UTC time. Do not paste a prompt or a dataset path into the ticket if the job was clinical.

## Contain

1. Drain the node so Slurm stops placing work. `CONFIRM_FAULT_INJECTION=yes acceptance/fault/inject_slurm_drain.sh <node>` uses the acceptance reason string. A production drain uses the site's reason and the same `scontrol` state.
2. Confirm the other nodes still show eight idle GPUs and that a running job which did not include the bad node is still running.
3. If the failure was inside a 32-GPU job, that job should already be terminal. If it is still `RUNNING` past the unkillable-step timeout, treat the hang as its own defect and `scancel` it.

## Restore

1. Collect `nvidia-smi -q`, `dcgmi diag -r 3` if the node is stable enough, and the kernel log for the Xid. Store them with the serial number.
2. Open the vendor ticket against the chassis serial. For a DGX system that is NVIDIA support. For a substitute chassis it is that vendor. Do not attach a DGX troubleshooting guide's expected wattage as if it were a measurement of a different server.
3. After repair, run the GPU health script and the intra-node NCCL gate on that node before `undrain`. A node returns to the pool only when bus bandwidth is at least 350 GB/s and health is clean.
4. If the node had been in the inference pool, repeat the same health checks and confirm the network policy still denies egress before the Deployment is scaled up.

## Escalate

If two GPUs on the same node fail in the same week, or a replacement does not clear the Xid, stop and use [escalation.md](escalation.md). Do not keep draining around a bad node and call the pod healthy.
