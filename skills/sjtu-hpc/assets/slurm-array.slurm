#!/bin/bash
#SBATCH --job-name=python-array
#SBATCH --partition=SELECT_PARTITION
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --array=1-10%2
#SBATCH --time=00:10:00
#SBATCH --output=%x-%A_%a.out
#SBATCH --error=%x-%A_%a.err

# Adapt array range/concurrency and map --task-id to a fixed input manifest.
# Each task must write separate outputs. Usage: sbatch --partition="${partition:?}" this.slurm script.py [args...]
set -euo pipefail
: "${HPC_PYTHON_MODULE:?Set HPC_PYTHON_MODULE to an available Python module}"
module load "$HPC_PYTHON_MODULE"
if (( $# == 0 )); then
    echo "Pass a Python script accepting --task-id, followed by its other arguments." >&2
    exit 64
fi
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
exec python3 -u "$@" --task-id "$SLURM_ARRAY_TASK_ID"
