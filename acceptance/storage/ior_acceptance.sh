#!/usr/bin/env bash
# O_DIRECT IOR acceptance against calc/sizing_report.json.
# Requires CONFIRM_STORAGE_TEST=yes and a SCRATCH directory on the parallel filesystem.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GATE_JSON="${ROOT}/calc/sizing_report.json"

if [[ "${CONFIRM_STORAGE_TEST:-}" != "yes" ]]; then
  echo "Refusing to write a multi-terabyte test file. Set CONFIRM_STORAGE_TEST=yes and SCRATCH." >&2
  exit 2
fi
if [[ -z "${SCRATCH:-}" ]]; then
  echo "SCRATCH must be a directory on the parallel filesystem." >&2
  exit 2
fi
if ! command -v ior >/dev/null 2>&1 || ! command -v srun >/dev/null 2>&1; then
  echo "ior and srun must both be on PATH." >&2
  exit 2
fi

mkdir -p "${SCRATCH}"
log="${SCRATCH}/ior-acceptance.log"
srun_exclusive=()
if [[ -z "${SLURM_JOB_ID:-}" ]]; then
  srun_exclusive=(--exclusive)
fi
# 32 tasks x 16 GiB x 4 segments. O_DIRECT bypasses the node page cache.
set +e
srun "${srun_exclusive[@]}" --nodes=4 --ntasks-per-node=8 \
  ior -w -r -o "${SCRATCH}/ior-accept.bin" -t 1m -b 16g -s 4 -F -e -C -a POSIX --posix.odirect \
  | tee "${log}"
ior_status=$?
set -e
rm -f "${SCRATCH}"/ior-accept.bin*
if [[ "${ior_status}" -ne 0 ]]; then
  echo "IOR exited ${ior_status}. Test files were removed." >&2
  exit "${ior_status}"
fi

python3 "${ROOT}/acceptance/storage/parse_ior.py" "${log}" --gate-json "${GATE_JSON}"
echo "Copy the JSON above into the ledger and set evidence_class to MEASURED only with serials and the manifest id."
