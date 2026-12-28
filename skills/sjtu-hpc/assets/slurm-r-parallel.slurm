#!/bin/bash
#SBATCH --job-name=r-parallel
#SBATCH --partition=SELECT_PARTITION
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=32G
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.out
#SBATCH --error=%x-%j.err

# A single R coordinator starts workers within this node's allocation.
# Usage: sbatch --partition="${partition:?}" this.slurm analysis.R [args...]
# The R script must read HPC_WORKERS and set its worker count accordingly.
# Example: future::plan(future::multisession, workers=as.integer(Sys.getenv("HPC_WORKERS")))
set -euo pipefail
: "${HPC_R_MODULE:?Set HPC_R_MODULE to an available R module}"
module load "$HPC_R_MODULE"
if (( $# == 0 )); then
    echo "Pass the R script and its arguments to sbatch." >&2
    exit 64
fi
export HPC_WORKERS="$SLURM_CPUS_PER_TASK"
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
exec Rscript "$@"
