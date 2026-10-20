# GPU health

```bash
acceptance/health/gpu_health_check.sh
RUN_DCGM_DIAG=yes acceptance/health/gpu_health_check.sh
```

The script exits if `nvidia-smi` is missing. It does not invent an eight-GPU pass. DCGM level 3 runs only when `RUN_DCGM_DIAG=yes`.

`nvbandwidth` is the one-node NVLink and PCIe copy tool. Install it on the pod and file its stdout with the node serial. This repository does not vendor a copy of the tool and does not ship a sample score.

Both checks are single-node. The 32-GPU result is the NCCL suite.
