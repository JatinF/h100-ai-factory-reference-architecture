# GPU sizing

The calculator is the sizing model. This directory does not keep a second copy of the formulas.

```bash
python calc/size_factory.py
```

The committed worksheet is `calc/sizing_report.md` and `calc/sizing_report.json`. Unit tests refuse a drift between that JSON and a fresh run.

What it answers:

- 32 GPUs, 2,560 GB HBM3, sparse and dense FP8 peaks (sparse figures are the NVIDIA with-sparsity specification; dense is half).
- Why a 70B Adam checkpoint fits in HBM3 when sharded, and why a 405B Adam state does not.
- Read gate 48.0 GB/s and write gate 37.8 GB/s.
- NCCL gates 350 GB/s intra-node and 35.0 GB/s inter-node, as gates, not as measurements.

Change an assumption in `calc/size_factory.py`, re-run the script, and commit the regenerated JSON with the code change.
