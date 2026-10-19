# Evidence policy

Every quantitative statement in this repository belongs to one class. The class is part of the statement. Mixing the classes is how a proposal gets misread as a deployment report.

| Class | Definition | Where it lives |
| --- | --- | --- |
| `SPEC` | A figure published by NVIDIA, Intel, ASHRAE as quoted by NVIDIA, or another cited document | [`sources.md`](sources.md) and the `SPEC_*` names in `calc/size_factory.py` |
| `ASSUMPTION` | A scope, workload, or product choice made by this reference | `ASSUMPTION_*` names, and the deviations list |
| `DERIVED` | Arithmetic whose inputs are `SPEC` or `ASSUMPTION` | `calc/size_factory.py` and `calc/sizing_report.md` |
| `GATE` | A threshold a future test must meet | `gates` in `calc/sizing_report.json` |
| `MEASURED` | A value observed on identified hardware, with the raw log kept | `results/runs/`, which is empty in this publication |
| `EXAMPLE` | A synthetic file used to test a parser or to show a schema | `acceptance/nccl/fixtures/`, `results/ledger.example.json` |

## Rules

1. A `GATE` is a decision about what "good enough" means. It is not a prediction that hardware will hit the number, and it is not a result.
2. A `DERIVED` value cites its inputs. Change an assumption only in `calc/size_factory.py`, regenerate the worksheet, and commit both files. The unit test `test_committed_worksheet_matches_the_model` fails if they drift.
3. Decimal prefixes in the worksheet are powers of 10. 1 GB/s is 1,000,000,000 bytes per second. 1 TB is 1,000,000,000,000 bytes. Operating-system tools often print GiB and need a conversion before they are compared with a gate.
4. Tensor-core peaks quoted from the H100 product specifications include NVIDIA's structured-sparsity figure. The worksheet also publishes the dense figure, which is half of the sparse figure (`DERIVED`).
5. When two NVIDIA documents disagree, both figures are kept and the design states which one it uses. The HBM bandwidth pair (3.35 TB/s per GPU on the current product page, and 24 TB/s aggregate in an earlier SuperPOD description) and the DGX heat pair (34,804 BTU/h in the planning guide, 38,557 BTU/h in the user guide) are handled that way.
6. A `MEASURED` record is valid only when it includes the hardware serials, the software manifest id, the UTC start time, the operator, the gate name, the raw log path, and `evidence_class` set to `MEASURED`. A record missing any of those stays `UNCLASSIFIED` and cannot close an acceptance item.
7. `EXAMPLE` content stays in fixture and schema files. It is not copied into an acceptance report.

## What this repository publishes

The publication contains `SPEC`, `ASSUMPTION`, `DERIVED`, `GATE`, and `EXAMPLE` material. It contains no `MEASURED` production results. A later operator can add `results/runs/<utc>/` on a real pod without changing the design documents, then link those runs from the ledger.

## What would make a figure invalid

- Treating the DGX datasheet phrase "32 petaFLOPS FP8" as a dense, achievable application FLOP rate. That datasheet number matches 8 × 3,958 TFLOPS, which is the with-sparsity peak (`DERIVED` 31.664 PFLOPS per node, rounded to 32 in the datasheet).
- Reporting NCCL algorithm bandwidth against a gate written for bus bandwidth. For all-reduce, bus bandwidth = algorithm bandwidth × 2 × (n − 1) / n.
- Comparing a cached filesystem read with the storage gate. The storage gate is an `O_DIRECT` aggregate.
- Filling a results table with the example fixture. The fixture's in-place bus bandwidth of 451.2 GB/s exists so the parser test has a row to read.
