# Slurm — batch training

The configuration examples that match the acceptance plan live next to the scripts:

- [../../acceptance/slurm/slurm.conf.example](../../acceptance/slurm/slurm.conf.example)
- [../../acceptance/slurm/gres.conf.example](../../acceptance/slurm/gres.conf.example)
- [../../acceptance/slurm/cgroup.conf.example](../../acceptance/slurm/cgroup.conf.example)

They are examples. `ClusterName` is `h100-refarch`. Nodes are `dgx0[1-4]`. `RealMemory` is a placeholder until `MemTotal` is read on the delivered node. CPU affinity in `gres.conf.example` is an assumption until `nvidia-smi topo -m` confirms it. Do not commit a password, a munge key, or an accounting database URI.

Slurm is the scheduler for exclusive GPU training, the NCCL acceptance job, and burn-in. It is not the scheduler for the long-running private inference service. That service is the Kubernetes namespace, on nodes that are not in a Slurm partition at the same time.

Partitions in the example: `h100` (3 days), `h100-long` (10 days), and `h100-smoke` (2 hours, higher priority). Accounting is required. MPS is off. The prologue runs the short GPU health check. DCGM level 3 is acceptance and weekly, not every prologue.

Narrative: [../../docs/slurm-and-operations.md](../../docs/slurm-and-operations.md).
