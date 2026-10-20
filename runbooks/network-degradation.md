# Network degradation

Use this when a multi-node job is slower than the last accepted NCCL run, or when all-reduce hangs or reports `#wrong`.

## Separate the two networks

NCCL for this design rides NDR. Checkpoints ride 100GbE. A slow checkpoint is [storage-bottleneck.md](storage-bottleneck.md), not this page.

## Checks

1. Confirm the job used four nodes and eight GPUs per node. A one-node job is judged against the 350 GB/s intra-node gate, not the 35 GB/s inter-node gate.
2. On each node, record the NDR port state. A port that is down is a defect even if the job still runs on the other plane.
3. Compare the cable map with the as-built drawing. NCCL rail order follows that map. A swapped OSFP cage moves a GPU onto the wrong leaf.
4. Re-run the four-node all-reduce from `acceptance/nccl/run_nccl_suite.sh` during a window when the nodes are exclusive. Five samples. File the worst bus bandwidth.
5. If the number is under 35.0 GB/s on an intact fabric, the acceptance gate fails. Look for a down port, a bad optical transceiver, or an ISL before you retune NCCL.

## Controlled degradation

Fault case F7 disables one NDR port with the subnet manager, reruns all-reduce, writes down the lower bus bandwidth or the non-zero exit, then re-enables the port and repeats the gate. A hang is a failed test, not a soft pass. SHARP is off in the baseline. Turning it on is a change, and this design claims no speedup from it.

## Escalate

One QM9700 down is a plane loss: every node has four NDR links left. New exclusive jobs may run reduced, and the sign-off should already say that. Call the fabric owner in [escalation.md](escalation.md) if a plane is still down after the port is re-enabled, or if `#wrong` is non-zero on a clean rerun. Do not replace a switch and also upgrade firmware in the same window.
