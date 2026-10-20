# Customer requirements

These are the requirements the reference is written to meet. Each one names the evidence class of the answer. A requirement is not met in production until the acceptance matrix carries `MEASURED` evidence from the chassis that will be operated.

| Requirement | Design response | Evidence today |
| --- | --- | --- |
| Train a 70B-class Adam workload on one pod | 0.98 TB checkpoint. Sharded state is about 30.6 GB per GPU, inside 80 GB HBM3. | `DERIVED`. Training has not been run. |
| Keep a 405B-class checkpoint and a path to train it | Checkpoint is 5.67 TB. Full Adam state does not fit in 2,560 GB HBM3. The design uses optimizer offload into host memory, about 1.42 TB of the 2 TB on each node, and still writes the full checkpoint. | `DERIVED`. A smoke job is a future measurement. |
| Serve a large model without sending prompts to a third party | 405B weights in FP8 are 405 GB and fit on one 640 GB node. BF16 weights are 810 GB and need more than one node. Inference runs in a private namespace with egress denied by default. | Fit is `DERIVED`. The deployment manifest is an example, not a running service. |
| Read a large imaging batch without stalling the step | Read gate 48.0 GB/s aggregate, from a 1.5 GB/s-per-GPU planning factor. | `GATE`. IOR has not been run. |
| Write two large checkpoints inside five minutes | Write gate 37.8 GB/s aggregate. | `GATE` |
| Keep retained checkpoints, a corpus, and free space | Working set 405.08 TB. Installed usable capacity 614.40 TB. | `DERIVED` from stated assumptions |
| Lose one power path without dropping a node | Three paths, each sized for half the rack, four supplies remaining. | `SPEC` of DGX PSU behavior, `DERIVED` path size. F8 is not yet executed. |
| Lose one InfiniBand switch without a silent hang | Jobs fail or finish the kill wait. Later jobs can run on four links per node, with the lower bus bandwidth recorded. | Design. F7 is not yet executed. |
| Prove the fabric before users arrive | NCCL Tests across 32 GPUs, DCGM on each node, IOR, Slurm isolation, fault cases, signed handoff. | Procedures exist. Results do not. |
| Keep clinical data off a public inference API | Zones, identity, audit, and retention in the security chapter. Synthetic imaging only in this repository. | Architecture. No certification is claimed. |
| Know whether on-premises cash beats a neocloud | Three-year model with labeled assumptions and a private-inference override. | `ASSUMPTION` prices. Not a quote. |

The workloads are targets. Publishing the arithmetic is not a claim that any of them has been trained or served here.
