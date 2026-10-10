from typing import Dict, Any

from src.vcf.biopython_utils import (
    ReferenceGenome,
)

from src.vcf.reference_validation import (
    validate_variant_against_reference,
)


def reference_aware_normalize(
    variant: Dict[str, Any],
    reference_genome: ReferenceGenome,
    context_flank: int = 10,
) -> Dict[str, Any]:
    """
    Perform reference-aware processing of a variant.

    This function:

        1. validates REF against the genome
        2. retrieves local sequence context
        3. returns the original variant plus
           reference information

    It does not silently modify the variant.
    """

    validation = (
        validate_variant_against_reference(
            variant,
            reference_genome,
        )
    )

    if not validation["valid"]:

        raise ValueError(
            validation["error"]
        )

    chromosome = variant[
        "chromosome"
    ]

    position = variant[
        "position"
    ]

    context = (
        reference_genome.get_context(
            chromosome,
            position,
            context_flank,
        )
    )

    result = dict(
        variant
    )

    result[
        "reference_validation"
    ] = {
        "reference_match": True,
        "validated_against_reference": True,
    }

    result[
        "reference_context"
    ] = context

    result[
        "reference_source"
    ] = str(
        reference_genome.path
    )

    return result