# Runbooks

These procedures assume the acceptance pod and a named operator. They do not assume the pod has already passed. Where a command could drain a node or stop a job, the fault-injection scripts still require `CONFIRM_FAULT_INJECTION=yes`.

| Procedure | When |
| --- | --- |
| [commissioning.md](commissioning.md) | First power-on through the acceptance matrix |
| [gpu-failure.md](gpu-failure.md) | Xid, ECC, or a missing GPU |
| [network-degradation.md](network-degradation.md) | A slow or incomplete NCCL job |
| [storage-bottleneck.md](storage-bottleneck.md) | Checkpoint or IOR below the gate |
| [node-loss.md](node-loss.md) | A node leaves the partition |
| [production-rollback.md](production-rollback.md) | Firmware or a change must come back |
| [escalation.md](escalation.md) | Who is called after the first checks |

Customer sign-off: [../acceptance/signoff-template.md](../acceptance/signoff-template.md).
