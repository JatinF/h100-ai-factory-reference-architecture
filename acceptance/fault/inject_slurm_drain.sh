#!/usr/bin/env bash
# Fault case F1. Drain or resume one Slurm node.
# Usage: CONFIRM_FAULT_INJECTION=yes inject_slurm_drain.sh dgx01 [--undrain]
set -euo pipefail

if [[ "${CONFIRM_FAULT_INJECTION:-}" != "yes" ]]; then
  echo "Refusing to change node state. Read docs/fault-injection.md and set CONFIRM_FAULT_INJECTION=yes." >&2
  exit 2
fi
if ! command -v scontrol >/dev/null 2>&1; then
  echo "scontrol is not on PATH." >&2
  exit 2
fi

action="drain"
node=""
for arg in "$@"; do
  case "${arg}" in
    --undrain) action="undrain" ;;
    *) node="${arg}" ;;
  esac
done
if [[ -z "${node}" ]]; then
  echo "usage: $0 <NodeName> [--undrain]" >&2
  exit 2
fi

reason="h100-refarch-acceptance-f1"
if [[ "${action}" == "drain" ]]; then
  scontrol update "NodeName=${node}" State=DRAIN Reason="${reason}"
else
  scontrol update "NodeName=${node}" State=RESUME
fi
sinfo -n "${node}" -o "%N %T %E"
