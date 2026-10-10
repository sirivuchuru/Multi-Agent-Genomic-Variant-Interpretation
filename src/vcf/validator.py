from typing import List, Tuple


VALID_BASES = {"A", "C", "G", "T", "N"}

SUPPORTED_GENOME_BUILDS = {
    "GRCh37",
    "GRCh38",
}


def normalize_chromosome(chromosome: str) -> str:
    """
    Normalize chromosome representation.

    Examples:
        chr12 -> 12
        Chr12 -> 12
        12    -> 12
    """

    chromosome = chromosome.strip()

    if chromosome.lower().startswith("chr"):
        chromosome = chromosome[3:]

    return chromosome


def validate_chromosome(
    chromosome: str,
) -> Tuple[bool, str | None]:

    chromosome = normalize_chromosome(
        chromosome
    )

    valid_chromosomes = {
        str(i)
        for i in range(1, 23)
    }

    valid_chromosomes.update({
        "X",
        "Y",
        "MT",
    })

    if chromosome not in valid_chromosomes:
        return (
            False,
            f"Unsupported chromosome: {chromosome}"
        )

    return True, None


def validate_position(
    position: int,
) -> Tuple[bool, str | None]:

    if not isinstance(position, int):
        return (
            False,
            "Position must be an integer"
        )

    if position <= 0:
        return (
            False,
            "Position must be greater than zero"
        )

    return True, None


def validate_allele(
    allele: str,
    allele_name: str,
) -> Tuple[bool, str | None]:

    if not isinstance(allele, str):
        return (
            False,
            f"{allele_name} must be a string"
        )

    allele = allele.upper()

    if not allele:
        return (
            False,
            f"{allele_name} cannot be empty"
        )

    invalid_bases = set(allele) - VALID_BASES

    if invalid_bases:

        return (
            False,
            f"{allele_name} contains invalid "
            f"bases: {sorted(invalid_bases)}"
        )

    return True, None


def determine_variant_type(
    reference: str,
    alternate: str,
) -> str:

    reference = reference.upper()
    alternate = alternate.upper()

    if len(reference) == 1 and len(alternate) == 1:

        if reference == alternate:
            return "NO_CHANGE"

        return "SNV"

    if len(reference) < len(alternate):
        return "INSERTION"

    if len(reference) > len(alternate):
        return "DELETION"

    return "COMPLEX"


def validate_genome_build(
    genome_build: str,
) -> Tuple[bool, str | None]:

    if genome_build not in SUPPORTED_GENOME_BUILDS:

        return (
            False,
            f"Unsupported genome build: "
            f"{genome_build}"
        )

    return True, None


def validate_variant(
    chromosome: str,
    position: int,
    reference: str,
    alternate: str,
    genome_build: str,
) -> dict:

    errors: List[str] = []

    chromosome = normalize_chromosome(
        chromosome
    )

    # ---------------------------------------------------------
    # Chromosome
    # ---------------------------------------------------------

    valid, error = validate_chromosome(
        chromosome
    )

    if not valid and error:
        errors.append(error)

    # ---------------------------------------------------------
    # Position
    # ---------------------------------------------------------

    valid, error = validate_position(
        position
    )

    if not valid and error:
        errors.append(error)

    # ---------------------------------------------------------
    # Reference allele
    # ---------------------------------------------------------

    valid, error = validate_allele(
        reference,
        "Reference allele"
    )

    if not valid and error:
        errors.append(error)

    # ---------------------------------------------------------
    # Alternate allele
    # ---------------------------------------------------------

    valid, error = validate_allele(
        alternate,
        "Alternate allele"
    )

    if not valid and error:
        errors.append(error)

    # ---------------------------------------------------------
    # Genome build
    # ---------------------------------------------------------

    valid, error = validate_genome_build(
        genome_build
    )

    if not valid and error:
        errors.append(error)

    # ---------------------------------------------------------
    # Variant type
    # ---------------------------------------------------------

    variant_type = determine_variant_type(
        reference,
        alternate
    )

    if variant_type == "NO_CHANGE":

        errors.append(
            "Reference and alternate alleles "
            "are identical"
        )

    # ---------------------------------------------------------
    # Final result
    # ---------------------------------------------------------

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "normalized_chromosome": chromosome,
        "variant_type": variant_type,
    }