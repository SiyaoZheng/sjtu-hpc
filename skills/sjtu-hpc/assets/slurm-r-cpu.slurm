#!/bin/bash
#SBATCH --job-name=r-cpu
#SBATCH --partition=SELECT_PARTITION
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.out
#SBATCH --error=%x-%j.err

# Set HPC_R_MODULE to a verified module, then: sbatch --partition="${partition:?}" this.slurm analysis.R [args...]
set -euo pipefail
: "${HPC_R_MODULE:?Set HPC_R_MODULE to an available R module}"
module load "$HPC_R_MODULE"
if (( $# == 0 )); then
    echo "Pass the R script and its arguments to sbatch." >&2
    exit 64
fi
export OMP_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export OPENBLAS_NUM_THREADS="$SLURM_CPUS_PER_TASK"
export MKL_NUM_THREADS="$SLURM_CPUS_PER_TASK"
exec Rscript "$@"
