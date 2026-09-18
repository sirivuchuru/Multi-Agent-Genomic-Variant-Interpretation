def normalize_chromosome(chromosome):
    """
    Normalize chromosome representation.

    Examples:
        chr17 -> 17
        CHR17 -> 17
        17    -> 17
    """

    chromosome = chromosome.strip().upper()

    if chromosome.startswith("CHR"):
        chromosome = chromosome[3:]

    return chromosome


def normalize_base_sequence(sequence):
    """
    Normalize DNA sequence to uppercase.
    """

    return sequence.strip().upper()


def determine_variant_type(reference, alternate):
    """
    Determine the basic variant type.
    """

    reference_length = len(reference)
    alternate_length = len(alternate)

    if reference_length == 1 and alternate_length == 1:

        if reference != alternate:
            return "SNV"

        return "NO_CHANGE"

    if reference_length == alternate_length:

        if reference != alternate:
            return "MNV"

        return "NO_CHANGE"

    if alternate_length > reference_length:
        return "INSERTION"

    if alternate_length < reference_length:
        return "DELETION"

    return "COMPLEX"


def normalize_variant(variant):
    """
    Normalize a parsed variant dictionary.
    """

    normalized = variant.copy()

    normalized["chromosome"] = normalize_chromosome(
        variant["chromosome"]
    )

    normalized["position"] = int(
        variant["position"]
    )

    normalized["reference"] = normalize_base_sequence(
        variant["reference"]
    )

    normalized["alternate"] = normalize_base_sequence(
        variant["alternate"]
    )

    normalized["variant_type"] = determine_variant_type(
        normalized["reference"],
        normalized["alternate"]
    )

    return normalized


if __name__ == "__main__":

    example_variant = {
        "chromosome": "chr17",
        "position": "7674220",
        "id": "rs121913529",
        "reference": "c",
        "alternate": "t",
        "quality": "100",
        "filter": "PASS",
        "info": "GENE=TP53"
    }

    normalized_variant = normalize_variant(
        example_variant
    )

    print("\nNORMALIZED VARIANT")
    print("------------------")

    for key, value in normalized_variant.items():
        print(f"{key}: {value}")