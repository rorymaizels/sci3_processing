import os
import pandas as pd
import subprocess
import shutil

sample_name = 'LDEP1'

tech_ids, bio_ids = [], []
for i in range(384):
    tech_ids.append(f"S{i+1}")
    bio_ids.append(f"LDEP1_S{i+1}")
for i in range(384):
    tech_ids.append(f"S{3*384+i+1}")
    bio_ids.append(f"LDEP1_S{i+1}")
sample_df = pd.DataFrame({'Technical Sample':tech_ids, 'Biological Sample':bio_ids})
sample_df.to_csv("LDEP1_samplesheet.csv")

fastqc_path = '/camp/lab/briscoej/data/STPs/babs/inputs/rory.maizels/asf/PM23234/20250306_LH00442_0102_A22LLGJLT4/fastqc/'

fastqc_files = [
    os.path.join(fastqc_path, o) 
    for o in os.listdir(fastqc_path) 
    if (o.split("_")[1] in tech_ids) and '.html' not in o
]

os.makedirs('./multiqc', exist_ok=True)
os.makedirs('./fastqc', exist_ok=True)

for file in fastqc_files:
    shutil.copytree(file, os.path.join('./fastqc', os.path.basename(file)), dirs_exist_ok=True)

subprocess.run(["multiqc", "-o", './multiqc', './fastqc'])