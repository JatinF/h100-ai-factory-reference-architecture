#!/usr/bin/env bash
# Run NCCL all-reduce acceptance samples and compare them with the worksheet gates.
# Prints JSON. Does not invent a result when nccl-tests or Slurm is absent.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
MODE="both"
EVIDENCE_CLASS="UNCLASSIFIED"
OUT_DIR=""
REPEATS=5
GATE_JSON="${ROOT}/calc/sizing_report.json"

usage() {
  echo "usage: $0 [--mode intra|inter|both] [--evidence-class CLASS] [--out-dir DIR] [--repeats N]" >&2
  exit 2
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --mode) MODE="$2"; shift 2 ;;
    --evidence-class) EVIDENCE_CLASS="$2"; shift 2 ;;
    --out-dir) OUT_DIR="$2"; shift 2 ;;
    --repeats) REPEATS="$2"; shift 2 ;;
    *) usage ;;
  esac
done

if ! command -v srun >/dev/null 2>&1; then
  echo "srun is not on PATH. This suite runs on the Slurm cluster under test." >&2
  exit 2
fi
if ! command -v all_reduce_perf >/dev/null 2>&1; then
  echo "all_reduce_perf is not on PATH. Install nccl-tests built with the cluster NCCL." >&2
  exit 2
fi
if [[ "${EVIDENCE_CLASS}" == "MEASURED" && -z "${OUT_DIR}" ]]; then
  echo "MEASURED runs require --out-dir so the raw logs are kept." >&2
  exit 2
fi
if [[ -n "${OUT_DIR}" ]]; then
  mkdir -p "${OUT_DIR}"
fi

srun_exclusive=()
if [[ -z "${SLURM_JOB_ID:-}" ]]; then
  srun_exclusive=(--exclusive)
fi

# Print the log path on stdout. Send the NCCL table to stderr and to the log file.
run_sample() {
  local label="$1"
  local index="$2"
  shift 2
  local log
  if [[ -n "${OUT_DIR}" ]]; then
    log="${OUT_DIR}/${label}-${index}.log"
  else
    log="$(mktemp)"
  fi
  "$@" | tee "${log}" >&2
  echo "${log}"
}

intra_nodes() {
  if [[ -n "${SLURM_JOB_NODELIST:-}" ]] && command -v scontrol >/dev/null 2>&1; then
    scontrol show hostnames "${SLURM_JOB_NODELIST}"
  else
    echo ""
  fi
}

collect_intra() {
  local node logs i log host_args status
  status=0
  while IFS= read -r node; do
    logs=()
    host_args=()
    if [[ -n "${node}" ]]; then
      host_args=(-w "${node}")
      echo "Intra-node all-reduce on ${node}" >&2
    fi
    for i in $(seq 1 "${REPEATS}"); do
      log="$(run_sample "intra-${node:-local}" "${i}" \
        srun "${srun_exclusive[@]}" --nodes=1 --ntasks=1 --gpus-per-node=8 "${host_args[@]}" \
        all_reduce_perf -b 8 -e 8G -f 2 -g 8)"
      logs+=("${log}")
    done
    python3 "${ROOT}/acceptance/nccl/parse_nccl.py" "${logs[@]}" \
      --gate-json "${GATE_JSON}" \
      --gate-name nccl_intranode_allreduce_busbw_GBps \
      --evidence-class "${EVIDENCE_CLASS}" || status=$?
  done < <(intra_nodes)
  return "${status}"
}

collect_inter() {
  local logs=() i log
  for i in $(seq 1 "${REPEATS}"); do
    log="$(run_sample inter "${i}" \
      srun "${srun_exclusive[@]}" --nodes=4 --ntasks-per-node=8 --gpus-per-node=8 \
      all_reduce_perf -b 8 -e 8G -f 2 -g 1)"
    logs+=("${log}")
  done
  python3 "${ROOT}/acceptance/nccl/parse_nccl.py" "${logs[@]}" \
    --gate-json "${GATE_JSON}" \
    --gate-name nccl_internode_allreduce_busbw_GBps \
    --evidence-class "${EVIDENCE_CLASS}"
}

status=0
case "${MODE}" in
  intra) collect_intra || status=$? ;;
  inter) collect_inter || status=$? ;;
  both)
    collect_intra || status=$?
    collect_inter || status=$?
    ;;
  *) usage ;;
esac

if [[ "${EVIDENCE_CLASS}" == "UNCLASSIFIED" ]]; then
  echo "Evidence class is UNCLASSIFIED. Pass --evidence-class MEASURED on the pod, with serials recorded in the ledger." >&2
fi
exit "${status}"
