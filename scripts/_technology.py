from collections import namedtuple
from typing import Optional

from ngs_tools.chemistry.SingleCellChemistry import SingleCellChemistry

from ngs_tools.chemistry.Chemistry import (
    SequencingStrand,
    SubSequenceDefinition,
    SubSequenceParser,
)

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