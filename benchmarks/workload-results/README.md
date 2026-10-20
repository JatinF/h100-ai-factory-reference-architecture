# Workload-result register

Measured rows go in this directory after a run. The published repository has **zero** rows.

| UTC start | Vendor | Chassis | Serial | Test | Evidence class | Log path |
| --- | --- | --- | --- | --- | --- | --- |

No Supermicro chassis is listed. No DGX chassis is listed. A specification in `docs/` is not a row.

When a run exists, store the raw log under `benchmarks/workload-results/runs/<utc>/` (that directory is gitignored) and add one row above. Also add a record to `evidence.json`, using [evidence.schema.json](evidence.schema.json). Required fields: vendor, chassis, serial, software manifest id, UTC start ending in `Z`, operator, `evidence_class` of `MEASURED`, and the log path. `acceptance/go_nogo.py` ignores this register until that JSON record is complete and the log file is in the tree.

Simulated and modeled numbers do not use this table. They stay in `calc/` and `calculators/tco/` with their own labels.
