#!/bin/bash
#SBATCH --job-name=python-cpu
#SBATCH --partition=SELECT_PARTITION
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.out
#SBATCH --error=%x-%j.err

# Set HPC_PYTHON_MODULE to a verified module, then: sbatch --partition="${partition:?}" this.slurm script.py [args...]
set -euo pipefail
: "${HPC_PYTHON_MODULE:?Set HPC_PYTHON_MODULE to an available Python module}"
module load "$HPC_PYTHON_MODULE"
if (( $# == 0 )); then
    echo "Pass the Python script and its arguments to sbatch." >&2
    exit 64
fi
# Single-process numerical work; use one thread per worker for process pools.
export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export OPENBLAS_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export MKL_NUM_THREADS="$SLURM_CPUS_PER_TASK"
exec python3 -u "$@"
