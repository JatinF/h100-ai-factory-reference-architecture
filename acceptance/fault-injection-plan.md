# Fault-injection plan

Maintenance window only. An operator who can put the node back is present. Scripts exit unless `CONFIRM_FAULT_INJECTION=yes`. None of them open a breaker. The detailed commands are in [../docs/fault-injection.md](../docs/fault-injection.md). This page maps those cases onto the four failures a customer asks about, and it states the pass condition.

The published repository has not executed any case. Status of every row is NOT-YET-EXECUTED.

| Customer scenario | Cases | What a pass looks like |
| --- | --- | --- |
| Node loss | F1 drain one node. F3 kill one NCCL rank. F9 pull one BMC cable. | A four-node job stays pending while the node is drained, then runs or hits its deadline with a recorded reason. A killed rank moves the job to a terminal non-zero state inside `KillWait` (30 s) and `UnkillableStepTimeout` (120 s). The other nodes' in-band job keeps running when one BMC cable is out, and Redfish answers after the cable is restored. |
| GPU faults | Detection is DCGM and `nvidia-smi`, not a provoked hardware fault. A GPU that must leave service is drained with F1. | Uncorrected ECC or an active thermal slowdown fails GPU health. Inducing an Xid by overheating a GPU or corrupting a driver is out of scope. |
| Network degradation | F7 disable one NDR port in the subnet manager. | The port shows down. The four-node all-reduce either finishes on the remaining links, with the lower bus bandwidth written down, or it exits non-zero. A hang past the Slurm time limit fails the setup. The port is re-enabled and the 35.0 GB/s gate is run again on the intact fabric. |
| Storage bottlenecks | F4 shut one storage link. F5 checkpoint checksum. F6 planned drive pull. A missed IOR gate is a defect, not an injection. | A 100 GB IOR write completes on the remaining storage link, then both bond members return. A checksum matches across nodes, and a one-byte flip of a *copy* is detected. One drive rebuilds onto a hot spare, the filesystem stays mounted, and the checksum still matches. Rebuild duration is recorded as `MEASURED`. |

## Also in the window

| Case | Pass |
| --- | --- |
| F2 cancel and release | `sacct` shows `CANCELLED`. `sinfo` shows eight GPUs free on every node within the epilog. |
| F8 one electrical path | A qualified electrician opens one path. Four of six supplies on each affected DGX stay energized and the node stays up. Repeat for each path. No script is provided. |

## Out of scope

- Faults inside a power supply.
- Induced Xid errors.
- Enclosure loss. Recovery is a restore, and the risk is accepted in the handoff rather than injected.
- Any fault against hardware that is not the acceptance pod.

## SLO the sign-off has to name

The design bound for a failed rank is the Slurm kill wait already in the example configuration: the job must leave `RUNNING` within 120 s of becoming unkillable, after a 30 s kill wait. The customer may write a tighter bound on the sign-off. Until that signature exists, 120 s is the acceptance bound (`ASSUMPTION` taken from the example `slurm.conf`). Storage rebuild has no numeric SLO in this design. The measured duration is reviewed, not compared with an invented limit.
