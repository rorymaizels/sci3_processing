import os
import sys
import gzip
import pandas as pd
import numpy as np
import subprocess


def create_whitelist(RT_barcode_file, ligation_barcode_file, output_folder):
    with open(RT_barcode_file, 'r') as file:
        rts = [line.strip() for line in file if line.strip()]
    with open(ligation_barcode_file, 'r') as file:
        lgs = [line.strip() for line in file if line.strip()]

    # Combine the barcodes
    combined = [f'{lg}{rt}' for lg in lgs for rt in rts]

    # Write combined barcodes to file
    file_path = os.path.join(output_folder, "whitelist.txt")
    with open(file_path, "w") as file:
        for item in combined:
            file.write(f"{item}\n")

if __name__ == "__main__":
    output_folder = sys.argv[1]
    RT_barcode_file = sys.argv[2]
    ligation_barcode_file = sys.argv[3]
    
    create_whitelist(RT_barcode_file, ligation_barcode_file, output_folder)
