# Workload-result register

Measured rows go in this directory after a run. The published repository has **zero** rows.

| UTC start | Vendor | Chassis | Serial | Test | Evidence class | Log path |
| --- | --- | --- | --- | --- | --- | --- |

No Supermicro chassis is listed. No DGX chassis is listed. A specification in `docs/` is not a row.

When a run exists, store the raw log under `benchmarks/workload-results/runs/<utc>/` (that directory is gitignored) and add one row above. Required fields in the log's companion note: vendor, chassis model, serial, software manifest id, UTC start, operator, gate name, and `evidence_class: MEASURED`.

Simulated and modeled numbers do not use this table. They stay in `calc/` and `calculators/tco/` with their own labels.
