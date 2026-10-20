# Storage benchmarks

Aggregate acceptance:

```bash
CONFIRM_STORAGE_TEST=yes SCRATCH=/path/on/filesystem acceptance/storage/ior_acceptance.sh
```

Checkpoint-shaped single client, not the gate:

```bash
CONFIRM_STORAGE_TEST=yes SCRATCH=/path/on/filesystem benchmarks/storage/fio_checkpoint.sh
```

Both scripts delete their test files and refuse to run without the confirmation variable. Compare IOR with 48.0 GB/s read and 37.8 GB/s write. Do not compare `fio` with the SuperPOD 40 GB/s per-node design goal.

`acceptance/storage/fixtures/example_ior.txt` is an `EXAMPLE` for the parser. It is not a filesystem result.
