# NCCL

Run the suite on the acceptance pod:

```bash
acceptance/nccl/run_nccl_suite.sh --evidence-class MEASURED --out-dir <run-dir>
```

The script refuses to start when `srun` or `all_reduce_perf` is missing. `MEASURED` requires `--out-dir`. Intra-node gate: 350 GB/s bus bandwidth on every node. Inter-node gate: 35.0 GB/s bus bandwidth, five repetitions, coefficient of variation at most 0.05.

`acceptance/nccl/fixtures/example_all_reduce.txt` is an `EXAMPLE` parse fixture. Its 451.2 GB/s figure is not a result and must not be copied into the register or the dashboard.

DCGM's NCCL plugin does not satisfy this directory. Multi-node evidence is standalone NCCL Tests.
