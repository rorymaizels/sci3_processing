#!/bin/bash
#SBATCH --job-name=sci3
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=1
#SBATCH --time=30:00
#SBATCH --mem=5G
#SBATCH --partition=ncpu
#SBATCH --output=sci3_%j.out

# 1. load arguments
source ./configuration/config.sh

# 2. create samplesheet and run QC
$python $sample_sheet_script

# 3. prepare directories
output=$home/${sample_name}_output
tmp_fastq=$output/modified_fastq
processed_folder=$output/data
alignment_folder=$output/alignment
readcount_folder=$output/count
mkdir -p $output $tmp_fastq $processed_folder $alignment_folder $readcount_folder

# 4. make or load reference
if [ "$create_reference" = "1" ]; then
    echo "Creating reference..."
    dynast ref -i $ref_path $ref_idx $ref_gtf
else
    echo "Reference creation is skipped."
fi

script_path="/camp/home/maizelr/home/users/maizelr/transcriptomics/sci3_processing/scripts"

# 5. create whitelist
$python $script_path/1_make_whitelist.py $output $rt_barcodes $ligation_barcodes

# 6. run pipeline:
sbatch $script_path/2_arrayed_sci.sh $sample_ids $fastq $output $tmp_fastq $processed_folder $alignment_folder $readcount_folder $num_of_cores $memory $ref_path $ref_gtf $python $trim_reads