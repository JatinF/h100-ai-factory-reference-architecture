# Production acceptance plan

Acceptance produces `MEASURED` records. This document defines the procedures and the gates. It does not contain results. Gates are read from `calc/sizing_report.json` so a worksheet change moves the scripts with it.

Run order:

1. Inventory and cable-map audit
2. GPU health, then DCGM diagnostics
3. Intra-node NCCL on each node
4. Slurm functional tests
5. Four-node NCCL
6. Storage IOR
7. Fault injection ([`fault-injection.md`](fault-injection.md))
8. Burn-in
9. Handoff signatures ([`handoff.md`](handoff.md))

A failed gate stops the sequence at that item. Later tests run only to gather evidence, and they are marked incomplete in the ledger.

## 1. Inventory

Record serial number, DGX OS build, GPU driver, CUDA, NCCL, MOFED, Slurm, filesystem version, and switch firmware in `acceptance/handoff/firmware_manifest.template.csv`. Compare the cable map to the BasePOD rule (four NDR ports to each QM9700) and to the OSFP-to-GPU table in [`compute-and-nvlink.md`](compute-and-nvlink.md). Every compute port is at 400 Gb/s link-up. Every storage port is at 100 Gb/s link-up.

## 2. GPU health

On each node:

```bash
acceptance/health/gpu_health_check.sh
RUN_DCGM_DIAG=yes acceptance/health/gpu_health_check.sh
```

| Check | Pass | Class |
| --- | --- | --- |
| GPUs visible | 8 on the node, 32 in the pod | `DERIVED` count |
| Uncorrectable ECC | 0 | Procedure gate |
| NVLink error counters during the check | No increase | Procedure gate |
| Thermal or hardware slowdown flags | Not active | Procedure gate |
| `dcgmi diag -r 3` | Pass on every GPU | Procedure gate |

Xid messages are interpreted with NVIDIA's public Xid catalog. Any uncorrectable ECC, any NVLink error that increments during the test, or any Xid NVIDIA classifies as fatal is a failure. The script's short mode is the job prologue. Level 3 diagnostics are the acceptance and weekly maintenance run.

## 3 and 5. NCCL

Tooling is `nccl-tests`, built against the NCCL version in the training image. The parser reads the largest message row and takes the in-place bus bandwidth, which is the twelfth whitespace-separated field in current `nccl-tests` output.

For all-reduce:

```text
bus bandwidth = algorithm bandwidth × 2 × (n − 1) / n
```

| n | Factor | Gate on bus bandwidth | Equivalent algorithm bandwidth |
| --- | --- | --- | --- |
| 8 | 1.75 | ≥ 350 GB/s | ≥ 200 GB/s |
| 32 | 1.9375 | ≥ 35.0 GB/s | ≥ 18.06 GB/s |

The 350 GB/s gate is a round number above 0.75 × 450 GB/s of one-direction NVLink (`GATE`). The 35.0 GB/s gate is 0.70 × 50 GB/s of one NDR port (`GATE`). Neither number is an NVIDIA guarantee and neither number is a measurement.

Intra-node, on each DGX system, one task using eight GPUs:

```bash
all_reduce_perf -b 8 -e 8G -f 2 -g 8
```

Inter-node, 32 tasks, one GPU each:

```bash
srun --nodes=4 --ntasks-per-node=8 --gpus-per-node=8 --exclusive \
  all_reduce_perf -b 8 -e 8G -f 2 -g 1
```

Repeat the gated all-reduce five times. The worst sample meets the gate, and the coefficient of variation is at most 0.05 (`GATE`). Also run `all_gather_perf`, `reduce_scatter_perf`, and `alltoall_perf` once at the same sizes and file the bus bandwidth as `MEASURED` with no numeric gate. A hang, a non-zero exit, or a `#wrong` count other than zero is a failure on every collective.

```bash
acceptance/nccl/run_nccl_suite.sh --mode both --evidence-class MEASURED --out-dir results/runs/<utc>
```

Use `--evidence-class MEASURED` only while logged into the pod under test. Anywhere else, leave the class as `UNCLASSIFIED`. The script never writes the example fixture into the run directory.

## 4. Slurm

Execute the job shapes in [`slurm-and-operations.md`](slurm-and-operations.md). Pass means the scheduler behavior matches that table and `sacct` has the records. Template configuration: `acceptance/slurm/`.

## 6. Storage

```bash
SCRATCH=/mnt/hpfs/acceptance CONFIRM_STORAGE_TEST=yes \
  acceptance/storage/ior_acceptance.sh
```

The script runs IOR with POSIX `O_DIRECT` and fsync, from 32 tasks across four nodes. Aggregate size is 32 × 16 GiB × 4 segments, about 2 TiB (`ASSUMPTION` of the test size). Direct I/O keeps the 2 TB page cache on each node out of the result. The parser reads IOR's parenthetical `MB/sec` figures and compares them with the JSON gates. A format it does not recognize fails closed.

| Gate | Value |
| --- | --- |
| `storage_read_GBps` | ≥ 48.0 |
| `storage_write_GBps` | ≥ 37.8 |

After IOR, copy a file of at least 100 GB to the filesystem, checksum it, read it back to a second node, and compare. Then run `mdtest` file-create for the record. There is no metadata numeric gate.

## 8. Burn-in

`ASSUMPTION`: the minimum burn-in is 8 hours of alternating DCGM level-3 diagnostics and the four-node all-reduce. A 72-hour burn-in is the recommendation when the maintenance window exists. Pass requires no fatal Xid, no ECC growth, no throttle flags, all NCCL samples inside the gates, and inlet temperature inside 5–30 °C (`SPEC` band). The duration actually run is written on the handoff form.

## Recording

Each procedure writes a directory under `results/runs/<utc>/` containing the raw log, the command line, the firmware-manifest id, and a one-row JSON object:

```json
{
  "evidence_class": "MEASURED",
  "test_id": "NCCL-AR-32GPU",
  "gate": "nccl_internode_allreduce_busbw_GBps",
  "value": null,
  "unit": "GB/s",
  "pass": null,
  "hardware_serials": [],
  "software_manifest": "manifest-id",
  "started_at": "UTC",
  "operator": "name"
}
```

`results/ledger.example.json` shows the shape with empty values and an `EXAMPLE` banner. Copy that schema. Do not copy the NCCL fixture numbers into it.
