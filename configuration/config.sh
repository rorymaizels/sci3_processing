#!/bin/bash
sample_name="example"

#paths:
home="/location/where/the/output/is/saved"
fastq="location/of/the/data"
python="location/of/your/conda/env/environment/bin/python"

rt_barcodes=".../configuration/rt.txt"
ligation_barcodes=".../configuration/ligation.txt"
sample_ids=".../samplesheet.csv"
sample_sheet_script=".../script/to/define/samples.py"

ref_gtf="/camp/home/maizelr/home/users/maizelr/transcriptomics/sci3_processing/references/GRCm39_gtf/Mus_musculus.GRCm39.104.gtf.gz"
ref_idx="/camp/home/maizelr/home/users/maizelr/transcriptomics/sci3_processing/references/GRCm39_idx/Mus_musculus.GRCm39.dna_sm.primary_assembly.fa"
ref_path="/camp/home/maizelr/home/users/maizelr/transcriptomics/sci3_processing/references/STAR"

#params:
num_of_cores=18
memory=280
trim_reads=1
create_reference=0