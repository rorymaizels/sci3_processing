#!/bin/bash
#SBATCH --job-name=sci3_sub
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=20
#SBATCH --time=2-00:00:00
#SBATCH --mem=300G
#SBATCH --partition=ncpu
#SBATCH --array=1-64
#SBATCH --output=sci3_sub%a.out

sample_ids=$1
fastq=$2 
output=$3
tmp_fastq=$4 
processed_folder=$5 
alignment_folder=$6
readcount_folder=$7
num_of_cores=$8
memory=$9
ref_path=${10}
ref_gtf=${11}
python=${12}
trim_reads=${13}

TASK_ID=$(expr ${SLURM_ARRAY_TASK_ID} - 1)
N_TASKS=${SLURM_ARRAY_TASK_COUNT}

module load cutadapt/4.2-GCCcore-11.3.0

script_path="/camp/home/maizelr/home/users/maizelr/transcriptomics/sci3_processing/scripts"

$python $script_path/3_sci3.py $sample_ids $fastq $output $tmp_fastq $processed_folder $alignment_folder $readcount_folder $num_of_cores $memory $ref_path $ref_gtf $trim_reads $TASK_ID $N_TASKS
