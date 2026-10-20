# Node loss

A missing node is a scheduling event first and a hardware event second.

## What users should see

- Slurm stops placing new work when the node is `DOWN` or `DRAIN`.
- A job that already held that node ends. With `KillWait=30` and `UnkillableStepTimeout=120`, a rank that cannot be signalled still has a bound. If the job is `RUNNING` after that bound, cancel it and file the hang.
- The other three nodes keep their GPUs. Release them with F2 if a cancelled job still shows an allocation.
- Inference on a different node is unaffected only when that node is in the inference pool and not in this Slurm job. If the lost node was serving inference, the Deployment should reschedule only onto nodes that are in the inference pool. It must not land on a Slurm node.

## Bring it back

1. Physical checks: power supplies (at least four energized for full performance), BMC link, and both networks.
2. If the BMC is the only thing down, follow F9. The DGX user guide specifies one BMC RJ45. A second path exists only if the site cabled one. Otherwise use the documented serial console. Do not invent a second BMC.
3. GPU health, then intra-node NCCL at or above 350 GB/s, then `undrain`.
4. Tell the operator named on the sign-off. A node that cannot return inside the window the customer wrote down is an escalation, not a quiet capacity shrink. The pod's acceptance is 32 GPUs. Running as 24 is a degraded mode and a NO-GO for any workload that required four nodes, including the 32-GPU all-reduce gate.

## Do not

- Do not power-cycle a DGX system to clear a Slurm state.
- Do not open a breaker. That is F8, and it belongs to an electrician.
- Do not mark the node `IDLE` to make a report look complete.
