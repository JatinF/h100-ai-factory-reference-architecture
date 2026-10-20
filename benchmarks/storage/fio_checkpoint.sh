#!/usr/bin/env bash
# Checkpoint-shaped fio on one client. This is not the cluster acceptance gate.
# The aggregate gate is IOR in acceptance/storage/ior_acceptance.sh.
# A single-node fio result must not be compared with the DGX SuperPOD 40 GB/s
# per-node design goal. See docs/architecture-decisions/ADR-004-storage-target.md.
set -euo pipefail

if [[ "${CONFIRM_STORAGE_TEST:-}" != "yes" ]]; then
  echo "Refusing to run fio. Set CONFIRM_STORAGE_TEST=yes and SCRATCH." >&2
  exit 2
fi
if [[ -z "${SCRATCH:-}" ]]; then
  echo "SCRATCH must be a directory on the filesystem under test." >&2
  exit 2
fi
if ! command -v fio >/dev/null 2>&1; then
  echo "fio is not on PATH. No result was produced." >&2
  exit 2
fi

# 64 GiB is large enough to pass page cache on a DGX-class node and small
# enough for a maintenance window. It is not a 5.67 TB checkpoint.
size="${FIO_SIZE:-64G}"
runtime="${FIO_RUNTIME:-60}"
out="${SCRATCH}/fio-checkpoint.json"
rm -f "${out}" "${SCRATCH}/fio-checkpoint.bin"

fio \
  --name=checkpoint-shape \
  --filename="${SCRATCH}/fio-checkpoint.bin" \
  --rw=write \
  --bs=1M \
  --size="${size}" \
  --ioengine=libaio \
  --direct=1 \
  --numjobs=1 \
  --iodepth=16 \
  --runtime="${runtime}" \
  --time_based=0 \
  --group_reporting \
  --output-format=json \
  --output="${out}"

status=$?
rm -f "${SCRATCH}/fio-checkpoint.bin"
if [[ "${status}" -ne 0 ]]; then
  echo "fio exited ${status}. The test file was removed." >&2
  exit "${status}"
fi

echo "fio wrote ${out}. Evidence class is NOT-YET-EXECUTED until an operator files this log as MEASURED with a serial, a UTC start, and a gate name." >&2
echo "Do not compare this single-client file with the 48.0 GB/s aggregate read gate or with the SuperPOD 40 GB/s per-node reference." >&2
echo "${out}"
