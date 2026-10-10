from typing import Dict, Any

from src.vcf.biopython_utils import (
    ReferenceGenome,
)


def validate_variant_against_reference(
    variant: Dict[str, Any],
    reference_genome: ReferenceGenome,
) -> Dict[str, Any]:
    """
    Validate a parsed/normalized VCF variant
    against an actual reference genome.

    This is separate from basic syntactic validation.

    Basic validation checks:
        - chromosome format
        - position
        - allele characters

    Reference validation checks:
        - does the REF allele actually match
          the reference genome?
    """

    chromosome = variant[
        "chromosome"
    ]

    position = variant[
        "position"
    ]

    reference = variant[
        "reference"
    ]

    try:

        matches = (
            reference_genome
            .validate_reference_allele(
                chromosome,
                position,
                reference,
            )
        )

    except ValueError as error:

        return {
            "valid": False,
            "reference_match": False,
            "error": str(error),
        }

    if not matches:

        return {
            "valid": False,
            "reference_match": False,
            "error": (
                "VCF REF allele does not "
                "match the reference genome"
            ),
        }

    return {
        "valid": True,
        "reference_match": True,
        "error": None,
    }