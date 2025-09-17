#!/bin/bash
#SBATCH --job-name=msamqc
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --time=24:00:00
#SBATCH --mem=200G
#SBATCH --partition=ncpu
#SBATCH --output=msamqc-%j.out

ml Anaconda3/2023.09-0
ml MultiQC/1.25.1

PYTHON=$1
SAMPLE_SHEET_SCRIPT=$2

$PYTHON $SCRIPT_PATH/sample_sheets_and_multiqc.py

python="/camp/home/maizelr/home/users/maizelr/.conda/envs/primer_design/bin/python"
$python sample_sheets_and_multiqc.py