# Production rollback

Rollback returns the pod to the last manifest the customer accepted. It does not move forward to a newer driver because the newer one is also untested.

## Before any change window

The sign-off names the last accepted manifest id and the person allowed to start a rollback. The firmware spreadsheet is a completed copy of `acceptance/handoff/firmware_manifest.template.csv`, stored with the report, not only the blank template in git.

Write down, before the change starts:

- GPU driver, CUDA, NCCL, DGX OS or the substitute vendor's OS build, Slurm version, and the filesystem version.
- Switch firmware on both QM9700, both SN4600C, and both SN2201.
- The as-built cable map revision.

## Triggers

- A change window misses an acceptance gate that the previous manifest passed.
- `#wrong` becomes non-zero, or a node loses GPUs, and the last change is the plausible cause.
- The customer asks to stop. That request is sufficient.

## Steps

1. Drain all four nodes. Let running work end or cancel it if the customer has agreed that the window may kill jobs.
2. Scale the inference Deployment to zero if any node in the window is in that pool.
3. Reinstall the accepted manifest. One class of component per attempt: drivers, or switch firmware, or Slurm. Not all three.
4. Run GPU health and the intra-node NCCL gate on every node touched. Run the 32-GPU all-reduce if the fabric or the NCCL library changed.
5. `undrain` only the nodes that pass. If the whole pod does not pass, the decision returns to NO-GO and the operator calls the customer approver.
6. File the logs. A rollback that "seemed fine" without a log is not a completed rollback.

## Stop conditions

Stop and escalate if the accepted manifest itself will not install, if a switch does not return to the subnet manager, or if health fails on a node nobody changed. Further attempts in the same night make the evidence harder to read.
