from pathlib import Path
from typing import Optional

from Bio import SeqIO


class ReferenceGenome:

    def __init__(
        self,
        fasta_path: str | Path,
    ):
        """
        Load reference genome FASTA data using Biopython.

        The input can be:

            1. A single FASTA file
            2. A directory containing FASTA files

        Chromosome FASTA files are commonly named:

            chr1.fa
            chr2.fa
            chr12.fa
            chrX.fa
        """

        self.path = Path(
            fasta_path
        )

        if not self.path.exists():
            raise FileNotFoundError(
                f"Reference path not found: "
                f"{self.path}"
            )

        self.records = {}

        self._load_reference()

    def _load_reference(self):
        """
        Load FASTA records using Biopython.
        """

        if self.path.is_file():

            self._load_fasta(
                self.path
            )

            return

        if self.path.is_dir():

            fasta_files = sorted(
                list(
                    self.path.glob(
                        "*.fa"
                    )
                )
                +
                list(
                    self.path.glob(
                        "*.fasta"
                    )
                )
            )

            if not fasta_files:

                raise FileNotFoundError(
                    "No FASTA files found in "
                    f"{self.path}"
                )

            for fasta_file in fasta_files:

                self._load_fasta(
                    fasta_file
                )

            return

        raise ValueError(
            f"Unsupported reference path: "
            f"{self.path}"
        )

    def _load_fasta(
        self,
        fasta_path: Path,
    ):
        """
        Load one FASTA file.
        """

        for record in SeqIO.parse(
            str(fasta_path),
            "fasta",
        ):

            self.records[
                record.id
            ] = record

    def available_contigs(self):

        return list(
            self.records.keys()
        )

    def resolve_contig(
        self,
        chromosome: str,
    ) -> Optional[str]:
        """
        Resolve chromosome naming differences.

        Examples:

            12
            chr12

        """

        chromosome = (
            str(chromosome)
            .strip()
        )

        candidates = [
            chromosome,
            chromosome.replace(
                "chr",
                "",
                1,
            ),
            f"chr{chromosome}",
        ]

        for candidate in candidates:

            if candidate in self.records:

                return candidate

        return None

    def get_base(
        self,
        chromosome: str,
        position: int,
    ) -> str:

        if position <= 0:

            raise ValueError(
                "Position must be greater "
                "than zero"
            )

        contig = (
            self.resolve_contig(
                chromosome
            )
        )

        if contig is None:

            raise ValueError(
                f"Chromosome '{chromosome}' "
                f"not found in reference"
            )

        record = self.records[
            contig
        ]

        if position > len(record.seq):

            raise ValueError(
                f"Position {position} is "
                f"outside chromosome "
                f"{contig}"
            )

        return str(
            record.seq[
                position - 1
            ]
        ).upper()

    def get_sequence(
        self,
        chromosome: str,
        start: int,
        end: int,
    ) -> str:

        if start <= 0:

            raise ValueError(
                "Start must be greater "
                "than zero"
            )

        if end < start:

            raise ValueError(
                "End must be >= start"
            )

        contig = (
            self.resolve_contig(
                chromosome
            )
        )

        if contig is None:

            raise ValueError(
                f"Chromosome '{chromosome}' "
                f"not found in reference"
            )

        record = self.records[
            contig
        ]

        if end > len(record.seq):

            raise ValueError(
                f"End position {end} is "
                f"outside chromosome "
                f"{contig}"
            )

        return str(
            record.seq[
                start - 1:end
            ]
        ).upper()

    def validate_reference_allele(
        self,
        chromosome: str,
        position: int,
        reference: str,
    ) -> bool:

        reference = (
            reference.strip()
            .upper()
        )

        if not reference:

            raise ValueError(
                "Reference allele cannot "
                "be empty"
            )

        end = (
            position
            + len(reference)
            - 1
        )

        reference_sequence = (
            self.get_sequence(
                chromosome,
                position,
                end,
            )
        )

        return (
            reference_sequence
            == reference
        )

    def get_context(
        self,
        chromosome: str,
        position: int,
        flank: int = 10,
    ) -> str:

        if flank < 0:

            raise ValueError(
                "Flank must be >= 0"
            )

        start = max(
            1,
            position - flank,
        )

        end = (
            position + flank
        )

        return self.get_sequence(
            chromosome,
            start,
            end,
        )