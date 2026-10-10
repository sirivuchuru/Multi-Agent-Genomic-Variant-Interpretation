from typing import Optional

from src.models.variant_models import (
    NormalizedVariant,
)


def build_gnomad_variant_id(
    variant: NormalizedVariant,
) -> str:
    """
    Build the gnomAD-style variant identifier.

    Format:
        chromosome-position-reference-alternate

    Example:
        12-25245350-C-G
    """

    return (
        f"{variant.coordinates.chromosome}-"
        f"{variant.coordinates.position}-"
        f"{variant.coordinates.reference}-"
        f"{variant.coordinates.alternate}"
    )


def build_variant_key(
    variant: NormalizedVariant,
) -> str:
    """
    Build the canonical internal variant key.

    Format:
        genome_build:chromosome:position:reference:alternate

    Example:
        GRCh38:12:25245350:C:G
    """

    return (
        f"{variant.coordinates.genome_build}:"
        f"{variant.coordinates.chromosome}:"
        f"{variant.coordinates.position}:"
        f"{variant.coordinates.reference}:"
        f"{variant.coordinates.alternate}"
    )


def build_spdi(
    variant: NormalizedVariant,
    accession: Optional[str] = None,
) -> Optional[str]:
    """
    Build an SPDI representation.

    Important:
    SPDI uses a zero-based position.

    Therefore the VCF/GRCh38 1-based position is
    converted by subtracting 1.

    Example:

        GRCh38:
        12:25245350:C>G

        SPDI:
        NC_000012.12:25245349:C:G

    The chromosome-to-accession mapping is only
    implemented for GRCh38 chromosomes here.
    """

    if accession is None:

        chromosome = (
            variant.coordinates.chromosome
        )

        if (
            variant.coordinates.genome_build
            == "GRCh38"
        ):

            if chromosome == "MT":

                accession = "NC_012920.1"

            elif chromosome.isdigit():

                accession = (
                    f"NC_"
                    f"{int(chromosome):06d}.12"
                )

            elif chromosome == "X":

                accession = "NC_000023.11"

            elif chromosome == "Y":

                accession = "NC_000024.10"

            else:

                return None

        else:

            return None

    zero_based_position = (
        variant.coordinates.position - 1
    )

    return (
        f"{accession}:"
        f"{zero_based_position}:"
        f"{variant.coordinates.reference}:"
        f"{variant.coordinates.alternate}"
    )


def build_hgvs_genomic(
    variant: NormalizedVariant,
) -> Optional[str]:
    """
    Build a basic genomic HGVS representation.

    This is a genomic-coordinate representation only.

    Example:
        NC_000012.12:g.25245350C>G

    Reference-sequence-aware HGVS normalization
    will be handled separately when required.
    """

    chromosome = (
        variant.coordinates.chromosome
    )

    genome_build = (
        variant.coordinates.genome_build
    )

    if genome_build != "GRCh38":

        return None

    if chromosome.isdigit():

        accession = (
            f"NC_"
            f"{int(chromosome):06d}.12"
        )

    elif chromosome == "X":

        accession = "NC_000023.11"

    elif chromosome == "Y":

        accession = "NC_000024.10"

    elif chromosome == "MT":

        accession = "NC_012920.1"

    else:

        return None

    return (
        f"{accession}:g."
        f"{variant.coordinates.position}"
        f"{variant.coordinates.reference}"
        f">"
        f"{variant.coordinates.alternate}"
    )