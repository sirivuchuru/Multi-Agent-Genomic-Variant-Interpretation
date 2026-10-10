from typing import Dict, Any, List

from src.models.variant_models import (
    NormalizedVariant,
    VariantCoordinates,
    VariantIdentifiers,
    VariantAnnotation,
)

from src.vcf.validator import (
    validate_variant,
    normalize_chromosome,
)


def normalize_allele(allele: str) -> str:
    """
    Normalize an allele representation.

    Rules:
    - Convert to uppercase
    - Remove surrounding whitespace
    """

    if not isinstance(allele, str):
        raise TypeError(
            "Allele must be a string"
        )

    return allele.strip().upper()


def normalize_variant_record(
    variant: Dict[str, Any],
) -> NormalizedVariant:
    """
    Convert a parsed VCF variant into the
    canonical NormalizedVariant Pydantic model.

    Validation is performed before the Pydantic
    model is created.

    Invalid variants are rejected rather than
    represented as valid canonical variants.
    """

    chromosome = normalize_chromosome(
        str(
            variant.get(
                "chromosome",
                ""
            )
        )
    )

    position = variant.get(
        "position"
    )

    reference = normalize_allele(
        variant.get(
            "reference",
            ""
        )
    )

    alternate = normalize_allele(
        variant.get(
            "alternate",
            ""
        )
    )

    genome_build = variant.get(
        "genome_build",
        "GRCh38"
    )

    # ---------------------------------------------------------
    # Validate BEFORE creating Pydantic model
    # ---------------------------------------------------------

    validation = validate_variant(
        chromosome=chromosome,
        position=position,
        reference=reference,
        alternate=alternate,
        genome_build=genome_build,
    )

    if not validation["valid"]:

        error_message = (
            "Variant validation failed:\n"
            + "\n".join(
                f" - {error}"
                for error in validation["errors"]
            )
        )

        raise ValueError(
            error_message
        )

    # ---------------------------------------------------------
    # Extract gene from INFO
    # ---------------------------------------------------------

    gene_symbol = None

    info = variant.get(
        "info",
        ""
    )

    if isinstance(info, str):

        for field in info.split(";"):

            if field.startswith("GENE="):

                gene_symbol = field.split(
                    "=",
                    1
                )[1].strip()

                break

    # ---------------------------------------------------------
    # Variant type
    # ---------------------------------------------------------

    variant_type = validation[
        "variant_type"
    ]

    # ---------------------------------------------------------
    # Construct canonical Pydantic model
    # ---------------------------------------------------------

    normalized_variant = NormalizedVariant(

        coordinates=VariantCoordinates(

            chromosome=chromosome,

            position=position,

            reference=reference,

            alternate=alternate,

            genome_build=genome_build,
        ),

        identifiers=VariantIdentifiers(

            rsid=(
                variant.get("id")
                if variant.get("id")
                and variant.get("id") != "."
                else None
            ),
        ),

        annotation=VariantAnnotation(

            gene_symbol=gene_symbol,

            variant_type=variant_type,
        ),

        source="VCF",

        validation_status="VALID",

        normalization_status="NORMALIZED",

        validation_errors=[],

        normalization_notes=[
            "Chromosome normalized",
            "Alleles converted to uppercase",
            "Canonical 1-based genomic representation created",
        ],
    )

    return normalized_variant


def normalize_multiallelic_variant(
    variant: Dict[str, Any],
) -> List[NormalizedVariant]:
    """
    Split a multi-allelic VCF record into
    separate canonical variants.

    Example:

        REF = A
        ALT = C,G

    becomes:

        A>C
        A>G
    """

    alternate = variant.get(
        "alternate",
        ""
    )

    if not isinstance(
        alternate,
        str
    ):
        raise TypeError(
            "Alternate allele must be a string"
        )

    alternate_alleles = [
        allele.strip()
        for allele in alternate.split(",")
        if allele.strip()
    ]

    normalized_variants = []

    for alt in alternate_alleles:

        single_variant = dict(
            variant
        )

        single_variant[
            "alternate"
        ] = alt

        normalized_variants.append(
            normalize_variant_record(
                single_variant
            )
        )

    return normalized_variants