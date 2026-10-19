#!/usr/bin/env bash
# Local GPU health snapshot for one DGX H100 node.
# Full DCGM level-3 diagnostics run only when RUN_DCGM_DIAG=yes.
# Exit 0 when the short checks pass. Exit 1 on a health failure. Exit 2 when the tools are absent.
set -euo pipefail

EXPECT="${GPU_EXPECT:-8}"

if ! command -v nvidia-smi >/dev/null 2>&1; then
  echo "nvidia-smi is not on PATH. Run this on a DGX node." >&2
  exit 2
fi

echo "== inventory =="
nvidia-smi -L
count="$(nvidia-smi -L | wc -l | tr -d ' ')"
echo "gpu_count=${count} expected=${EXPECT}"
if [[ "${count}" -ne "${EXPECT}" ]]; then
  echo "GPU count mismatch" >&2
  exit 1
fi

echo "== query =="
nvidia-smi --query-gpu=index,uuid,ecc.errors.uncorrected.volatile.total,temperature.gpu,clocks_throttle_reasons.sw_thermal_slowdown,clocks_throttle_reasons.hw_thermal_slowdown --format=csv

python3 - "${EXPECT}" <<'PY'
import csv, subprocess, sys
expected = int(sys.argv[1])
raw = subprocess.check_output([
    "nvidia-smi",
    "--query-gpu=index,ecc.errors.uncorrected.volatile.total,clocks_throttle_reasons.sw_thermal_slowdown,clocks_throttle_reasons.hw_thermal_slowdown",
    "--format=csv,noheader",
], text=True)
rows = list(csv.reader(raw.splitlines()))
if len(rows) != expected:
    sys.exit(f"parsed {len(rows)} rows, expected {expected}")
for row in rows:
    index, ecc, sw, hw = [cell.strip() for cell in row]
    if ecc not in {"0", "[N/A]"}:
        # [N/A] means the field is unsupported; a number above zero fails.
        if ecc != "0":
            sys.exit(f"GPU {index} uncorrectable ECC = {ecc}")
    for flag, name in ((sw, "sw_thermal_slowdown"), (hw, "hw_thermal_slowdown")):
        if flag.lower() in {"active", "1"}:
            sys.exit(f"GPU {index} {name} is active")
print("short checks passed")
PY

echo "== nvlink =="
nvidia-smi nvlink --status || echo "nvlink status command returned non-zero; record the output and compare with the installed driver."

if [[ "${RUN_DCGM_DIAG:-}" == "yes" ]]; then
  if ! command -v dcgmi >/dev/null 2>&1; then
    echo "dcgmi is not on PATH." >&2
    exit 2
  fi
  echo "== dcgmi diag -r 3 =="
  dcgmi diag -r 3
else
  echo "DCGM level 3 skipped. Acceptance requires RUN_DCGM_DIAG=yes."
fi
