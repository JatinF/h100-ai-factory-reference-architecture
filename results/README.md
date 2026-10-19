# Results ledger

This directory is the place where a future operator records `MEASURED` acceptance data. The published repository does not contain a production measurement.

| Path | What it is |
| --- | --- |
| `ledger.example.json` | Schema and empty rows, tagged `EXAMPLE` |
| `runs/` | Git-ignored directory for raw logs from a real pod |

A row becomes `MEASURED` only when the operator fills `value`, `pass`, `hardware_serials`, `software_manifest`, `started_at`, and `operator`, and stores the raw log under `runs/`. Leaving `value` null is the honest state of this publication.

Do not paste numbers from `acceptance/nccl/fixtures/example_all_reduce.txt` into the ledger. That file is a parser fixture. Its 451.2 GB/s figure is synthetic.
