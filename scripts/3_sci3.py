import os
import sys
import shutil
import gzip
import pandas as pd
import numpy as np
import subprocess
from collections import namedtuple
from typing import Optional

from ngs_tools.chemistry.SingleCellChemistry import SingleCellChemistry

from ngs_tools.chemistry.Chemistry import (
    SequencingStrand,
    SubSequenceDefinition,
    SubSequenceParser,
)

from dynast.align import align as dynast_align
from dynast.count import count as dynast_count

def find_fastq_files(fastq_folder, sample_ids, read_type):
    files = []
    for sample_id in sample_ids:
        files.extend(sorted([
            os.path.join(fastq_folder, file)
            for file in os.listdir(fastq_folder)
            if f"_{sample_id}_" in file and f"_{read_type}_" in file
        ]))
    return files

def merge_fastq_files(input_files, output_file):
    with open(output_file, "wb") as out_f:
        subprocess.run(["cat"] + input_files, stdout=out_f)

def aggregate_fastqs(
    sample_name,
    fastq_folder,
    output_folder,
    sample_df,
    technical_column='Technical Sample',
    biological_column='Biological Sample',
):
    technical_samples = sample_df[sample_df[biological_column]==sample_name][technical_column].tolist()

    r1_output = os.path.join(output_folder, f"{sample_name}.R1.fastq.gz")
    r2_output = os.path.join(output_folder, f"{sample_name}.R2.fastq.gz")

    r1_files = find_fastq_files(fastq_folder, technical_samples, "R1")
    merge_fastq_files(r1_files, r1_output)

    r2_files = find_fastq_files(fastq_folder, technical_samples, "R2")
    merge_fastq_files(r2_files, r2_output)
    
def edit_read1(sample, input_folder, output_folder):
    input_path = input_folder + "/" + sample + ".R1.fastq.gz"
    output_path = output_folder + "/" + sample + ".R1.fastq.gz"
    infile = gzip.open(input_path, 'rt')
    outfile = gzip.open(output_path, 'wb')
    
    head = infile.readline()
    while(head):
        # read in the entry
        seq1 = infile.readline()
        plus = infile.readline()
        qual = infile.readline()
        
        # pull out the sequence components
        lig = seq1[0:10]
        adp = seq1[10:16]
        umi = seq1[16:24]
        rev = seq1[24:34]
        
        # and the corresponding quality scores
        ligq = qual[0:10]
        adpq = qual[10:16]
        umiq = qual[16:24]
        revq = qual[24:34]

        # make reconstructed sequences
        new_seq1 = lig + rev + umi + '\n'
        new_qual = ligq + revq + umiq + '\n'
        
        # write entry into output with new sequences
        outfile.write(head.encode())
        outfile.write(new_seq1.encode())
        outfile.write(plus.encode())
        outfile.write(new_qual.encode())

        # let's go again
        head = infile.readline()

def trim_read2(sample, input_folder, output_folder):
    subprocess.run(
        [
            "cutadapt",
            "-a", "A{3}$",
            "-n", "10",
            "-o", f"{output_folder}/{sample}.R2.fastq.gz",
            f"{input_folder}/{sample}.R2.fastq.gz"

        ]
    )

if __name__ == "__main__":
    sample_sheet = sys.argv[1]
    fastq=sys.argv[2]
    output_folder=sys.argv[3]
    tmp_fastq=sys.argv[4]
    processed_folder=sys.argv[5]
    alignment_folder=sys.argv[6]
    readcount_folder=sys.argv[7]
    num_of_cores=int(sys.argv[8])
    memory=int(sys.argv[9])
    ref_path=sys.argv[10]
    ref_gtf=sys.argv[11]
    trim_reads=int(sys.argv[12])
    task_id=int(sys.argv[13])
    n_tasks=int(sys.argv[14])        
    
    whitelist_path = output_folder+"/whitelist.txt"
    with open(whitelist_path, 'r') as f:
        barcodes = set(line.strip() for line in f if not line.isspace())

    Technology = namedtuple('Technology', ['name', 'chemistry', 'additional_args'])

    sci3_chemistry = SingleCellChemistry(
        name='sciRNAseq3',
        description=(
            'Three-level combinatorial indexing.'
        ),
        n=2,
        strand=SequencingStrand.UNSTRANDED,
        cdna_parser=SubSequenceParser(SubSequenceDefinition(1)),
        cell_barcode_parser=SubSequenceParser(SubSequenceDefinition(0, 0, 20)),
        umi_parser=SubSequenceParser(SubSequenceDefinition(0, 20, 8)),
    )

    sci3_technology = Technology(
        'sciRNAseq3',
        sci3_chemistry.reorder([1, 0]), 
        None
    )
    
    sample_df = pd.read_csv(sample_sheet)
    unique_bio_samples = sample_df["Biological Sample"].unique()
    cur_samples = np.array_split(unique_bio_samples, n_tasks)[task_id]

    for sample in cur_samples:
        # 1 aggregate and relocate to tmp folder for R1 and R2
        aggregate_fastqs(
            sample_name=sample,
            fastq_folder=fastq,
            output_folder=tmp_fastq,
            sample_df=sample_df,
        )
        # 2 edit read 1 to processed folder
        edit_read1(
            sample=sample, 
            input_folder=tmp_fastq, 
            output_folder=processed_folder
        )
        
        # 3 trim read 2 to processed folder
        if trim_reads==1:
            trim_read2(
                sample=sample, 
                input_folder=tmp_fastq, 
                output_folder=processed_folder
            )
        else:
            shutil.copy(
                f"{tmp_fastq}/{sample}.R2.fastq.gz",
                f"{processed_folder}/{sample}.R2.fastq.gz"
            )
        
        # 4 delete tmp fastqs
        os.remove(f"{tmp_fastq}/{sample}.R1.fastq.gz")
        os.remove(f"{tmp_fastq}/{sample}.R2.fastq.gz")
        

        # run!        
        CDNA_FASTQ = f"{processed_folder}/{sample}.R2.fastq.gz"
        BARCODE_UMI_FASTQ = f"{processed_folder}/{sample}.R1.fastq.gz"
        align_dir = f"{alignment_folder}/{sample}"
        align_tmp = f"{alignment_folder}/tmpA/{sample}"
        count_dir = f"{readcount_folder}/{sample}"
        count_tmp = f"{readcount_folder}/tmpC/{sample}"
        os.system(f"mkdir -p {align_dir} {align_tmp} {count_dir} {count_tmp}")

        dynast_align(
            fastqs=(CDNA_FASTQ, BARCODE_UMI_FASTQ),
            index_dir=ref_path,
            out_dir=align_dir,
            technology=sci3_technology,
            whitelist_path=whitelist_path,
            strand='unstranded',
            n_threads=num_of_cores,
            temp_dir=align_tmp,
            overrides={"--outBAMsortingBinsN": "200", "--limitBAMsortRAM": str(int(memory * 0.8 * 1e9))   
            }
        )
        
        dynast_count(
            bam_path=f"{align_dir}/Aligned.sortedByCoord.out.bam",
            gtf_path=ref_gtf,
            out_dir=count_dir,
            strand='unstranded',
            umi_tag="UB",
            barcode_tag="CB",
            barcodes=barcodes,
            control=False,
            quality=27,
            n_threads=num_of_cores,
            temp_dir=count_tmp,
            velocity=True,
            strict_exon_overlap=False,
            dedup_mode='exon',
            by_name=True,
        )
        
        #remove temp and unnecessary files
        shutil.rmtree(align_tmp)
        shutil.rmtree(count_tmp)        
        os.remove(f"{count_dir}/conversions.csv")
        os.remove(f"{count_dir}/convs.pkl.gz")
        os.remove(f"{count_dir}/genes.pkl.gz") 
        os.remove(f"{count_dir}/rates_spliced.csv")
        os.remove(f"{count_dir}/rates_X.csv")
        os.remove(f"{count_dir}/alignments.csv")
        os.remove(f"{count_dir}/conversions.idx")
        os.remove(f"{count_dir}/counts_TC.csv")
        os.remove(f"{count_dir}/rates.csv")
        os.remove(f"{count_dir}/rates_unspliced.csv")
        os.remove(f"{processed_folder}/{sample}.R1.fastq.gz")
        os.remove(f"{processed_folder}/{sample}.R2.fastq.gz")


        
        
