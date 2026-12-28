#!/bin/bash
#SBATCH --job-name=python-gpu
#SBATCH --partition=SELECT_PARTITION
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gres=gpu:1
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.out
#SBATCH --error=%x-%j.err

# Set CPU count and host memory for the selected partition and workload.
# Prepare packages/model files first. Set a verified HPC_PYTHON_MODULE.
# Usage: sbatch --partition="${partition:?}" --cpus-per-task="${cpus:?}" --mem="${memory:?}" this.slurm script.py [args...]
set -euo pipefail
: "${HPC_PYTHON_MODULE:?Set HPC_PYTHON_MODULE to an available Python module}"
module load "$HPC_PYTHON_MODULE"
if (( $# == 0 )); then
    echo "Pass the Python script and its arguments to sbatch." >&2
    exit 64
fi
# Slurm controls CUDA_VISIBLE_DEVICES. Configure CPU threads for the application.
exec python3 -u "$@"
