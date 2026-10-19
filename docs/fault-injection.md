# Fault injection

Fault injection runs in a maintenance window, on the acceptance pod, with an operator who can put the nodes back. Scripts exit immediately unless `CONFIRM_FAULT_INJECTION=yes`. None of them open a breaker, pull a power cord, or write outside the scratch directory named on the command line.

The pass condition for every case is observable behavior: a clean failure, a clean degradation, or a clean recovery. A job that stays `RUNNING` after it has lost a rank, or a checksum that does not match, is a failed acceptance item.

## Cases

### F1. Drain one node

```bash
CONFIRM_FAULT_INJECTION=yes acceptance/fault/inject_slurm_drain.sh dgx01
```

Submit a 4-node exclusive job. It stays pending while `dgx01` is drained. `undrain` the node and the job runs, or the job ends on its deadline with a recorded pending reason. Return the node to `IDLE`. This uses Slurm's normal drain state.

### F2. Cancel and release

Start a 4-node job, `scancel` it, and confirm `sinfo` shows eight GPUs free on every node within the epilog time. `sacct` shows `CANCELLED`.

### F3. Kill one rank

```bash
CONFIRM_FAULT_INJECTION=yes sbatch acceptance/fault/inject_rank_failure.sbatch
```

The batch script starts 32 ranks and sends `SIGKILL` to one of them. Slurm must move the job to a terminal non-zero state. The kill-wait and unkillable-step timeouts in the installed `slurm.conf` are the bound. Record the elapsed time from the signal to the terminal state. If the job is still `RUNNING` after that bound, acceptance fails and the hang is treated as a defect in the prologue, the PMI, or the NCCL watchdog settings.

### F4. Drop one storage link

On one node, in the maintenance window, shut one of the two bonded storage interfaces (`ip link set <dev> down`). A new IOR write of 100 GB on that node completes through the remaining interface. Bring the interface back and confirm the bond shows both members. This needs root on the node. The script is intentionally not automated beyond the documentation of the command, because the interface name is site-specific and a wrong device name would take down the management path.

### F5. Checkpoint integrity

Write a file of at least 0.98 TB, or a shorter stand-in of at least 100 GB if the window is limited, to the scratch path. Record SHA-256. Read it back from a different node. Hashes match. Separately, flip one byte of a *copy* on the scratch path and confirm the checker reports a mismatch. The corrupted copy is deleted before the window ends. The test never writes into another project's directory.

### F6. Planned drive pull

With the storage vendor's procedure, remove one data drive. Confirm the stripe rebuilds onto the hot spare, the filesystem stays mounted, and a checksum from F5 still matches after rebuild. Record the rebuild duration as `MEASURED`. Reinsert the drive and return the spare to spare status.

### F7. InfiniBand link, administrative

With the subnet manager, disable one NDR port on one QM9700. Confirm the port state is down, then rerun the four-node all-reduce. Expected: the test either passes on the remaining links, with the lower bus bandwidth recorded, or it fails with a non-zero exit. A hang past the Slurm time limit is a failure of the test setup. Re-enable the port and repeat the all-reduce against the 35.0 GB/s gate.

### F8. Power path

Performed by a qualified electrician, following the DGX SuperPOD data-center design guide: open the breaker for one path, confirm four of six PSUs on each affected DGX system stay energized and the node stays up, then close the breaker. Repeat for each path. Personal protective equipment is required; the planning guide calls out weight, heat, and acoustic level specifically. This repository does not provide a script for F8.

### F9. BMC unreachable

Remove one node's BMC cable from the out-of-band switch. Confirm the other BMC path is the supported recovery if a second SN2201 port was cabled, or confirm the documented serial/console procedure if the node has a single BMC NIC (the DGX user guide specifies one BMC RJ45, `SPEC`). In-band the compute job on the other nodes keeps running. Restore the cable and confirm Redfish answers.

## Out of scope

- Generating electrical faults inside a PSU.
- Inducing Xid errors by overheating a GPU or by corrupting a driver.
- Testing enclosure-loss recovery. That risk is accepted and documented, not injected, because recovery is a restore from backup rather than a fabric property.
- Any fault against hardware that is not the acceptance pod.
