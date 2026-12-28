#!/bin/bash
#SBATCH --job-name=large-memory
#SBATCH --partition=SELECT_PARTITION
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=500G
#SBATCH --time=1-00:00:00
#SBATCH --output=%x-%j.out
#SBATCH --error=%x-%j.err

# Example: huge offers up to 3 TB/node; 192c6t up to 6 TB/node. Check current limits.
# Set resource requests from actual peak memory and thread use.
# Usage: sbatch --partition="${partition:?}" this.slurm script.py [args...]
set -euo pipefail
: "${HPC_PYTHON_MODULE:?Set HPC_PYTHON_MODULE to an available Python module}"
module load "$HPC_PYTHON_MODULE"
if (( $# == 0 )); then
    echo "Pass the Python script and its arguments to sbatch." >&2
    exit 64
fi
export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export OPENBLAS_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export MKL_NUM_THREADS="$SLURM_CPUS_PER_TASK"
exec python3 -u "$@"
