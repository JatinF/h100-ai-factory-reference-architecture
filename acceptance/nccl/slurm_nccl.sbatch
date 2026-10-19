#!/bin/bash
#SBATCH --job-name=nccl-accept
#SBATCH --partition=h100-smoke
#SBATCH --nodes=4
#SBATCH --exclusive
#SBATCH --time=02:00:00
#SBATCH --output=nccl-accept-%j.out

# Submit from the repository root:
#   sbatch acceptance/nccl/slurm_nccl.sbatch
# The output is UNCLASSIFIED unless EVIDENCE_CLASS=MEASURED is exported
# and RESULTS_DIR points at a directory that will hold the raw logs.

set -euo pipefail
CLASS="${EVIDENCE_CLASS:-UNCLASSIFIED}"
OUT="${RESULTS_DIR:-}"
args=(--mode both --evidence-class "${CLASS}" --repeats 5)
if [[ -n "${OUT}" ]]; then
  args+=(--out-dir "${OUT}")
fi
bash "${SLURM_SUBMIT_DIR}/acceptance/nccl/run_nccl_suite.sh" "${args[@]}"
