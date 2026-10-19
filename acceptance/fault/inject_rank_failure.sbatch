#!/bin/bash
#SBATCH --job-name=f3-rank-loss
#SBATCH --partition=h100-smoke
#SBATCH --nodes=4
#SBATCH --ntasks=32
#SBATCH --ntasks-per-node=8
#SBATCH --gpus-per-node=8
#SBATCH --exclusive
#SBATCH --time=00:10:00
#SBATCH --output=f3-rank-loss-%j.out

# Fault case F3. Rank 0 receives SIGKILL. Slurm must end the step.
# Submit only with CONFIRM_FAULT_INJECTION=yes in the environment.

set -euo pipefail
if [[ "${CONFIRM_FAULT_INJECTION:-}" != "yes" ]]; then
  echo "Refusing to kill a rank. Set CONFIRM_FAULT_INJECTION=yes." >&2
  exit 2
fi

srun --kill-on-bad-exit=1 --ntasks=32 --gpus-per-task=1 bash -c '
  if [[ "${SLURM_PROCID}" == "0" ]]; then
    sleep 5
    kill -KILL $$
  else
    sleep 120
  fi
'
