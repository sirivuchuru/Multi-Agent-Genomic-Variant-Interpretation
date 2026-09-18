from pathlib import Path


REQUIRED_COLUMNS = [
    "#CHROM",
    "POS",
    "ID",
    "REF",
    "ALT",
    "QUAL",
    "FILTER",
    "INFO"
]

VALID_BASES = set("ACGTN")


def validate_vcf(file_path):
    """
    Validate the basic structure and variant records of a VCF file.

    Returns:
        dict containing validation status, errors and warnings.
    """

    file_path = Path(file_path)

    errors = []
    warnings = []

    if not file_path.exists():
        errors.append(f"VCF file does not exist: {file_path}")

        return {
            "valid": False,
            "errors": errors,
            "warnings": warnings
        }

    header_found = False
    column_header_found = False
    variant_count = 0

    with file_path.open("r") as file:

        for line_number, line in enumerate(file, start=1):

            line = line.rstrip("\n")

            # Empty lines are ignored
            if not line:
                continue

            # VCF metadata
            if line.startswith("##"):
                continue

            # Column header
            if line.startswith("#CHROM"):

                header_found = True
                column_header_found = True

                columns = line.split("\t")

                if columns != REQUIRED_COLUMNS:
                    errors.append(
                        f"Line {line_number}: "
                        f"Invalid VCF columns. Expected: {REQUIRED_COLUMNS}"
                    )

                continue

            # Variant record
            fields = line.split("\t")

            if not column_header_found:
                errors.append(
                    f"Line {line_number}: "
                    "Variant record appears before #CHROM header."
                )
                continue

            if len(fields) != 8:
                errors.append(
                    f"Line {line_number}: "
                    f"Expected 8 columns, found {len(fields)}."
                )
                continue

            chromosome = fields[0]
            position = fields[1]
            reference = fields[3]
            alternate = fields[4]
            quality = fields[5]
            filter_value = fields[6]

            # Chromosome validation
            if not chromosome:
                errors.append(
                    f"Line {line_number}: Chromosome is missing."
                )

            # Position validation
            try:
                position_value = int(position)

                if position_value <= 0:
                    errors.append(
                        f"Line {line_number}: "
                        "Position must be greater than 0."
                    )

            except ValueError:
                errors.append(
                    f"Line {line_number}: "
                    f"Invalid position: {position}"
                )

            # REF validation
            if not reference:
                errors.append(
                    f"Line {line_number}: REF is missing."
                )

            elif reference != ".":
                invalid_ref = set(reference.upper()) - VALID_BASES

                if invalid_ref:
                    errors.append(
                        f"Line {line_number}: "
                        f"Invalid REF bases: {invalid_ref}"
                    )

            # ALT validation
            if not alternate:
                errors.append(
                    f"Line {line_number}: ALT is missing."
                )

            elif alternate != ".":

                alternate_values = alternate.split(",")

                for alt in alternate_values:

                    invalid_alt = set(alt.upper()) - VALID_BASES

                    if invalid_alt:
                        errors.append(
                            f"Line {line_number}: "
                            f"Invalid ALT bases: {invalid_alt}"
                        )

            # QUAL validation
            if quality not in [".", ""]:

                try:
                    float(quality)

                except ValueError:
                    errors.append(
                        f"Line {line_number}: "
                        f"Invalid QUAL value: {quality}"
                    )

            # FILTER validation
            if filter_value == "":
                errors.append(
                    f"Line {line_number}: FILTER is missing."
                )

            variant_count += 1

    # Header checks
    if not header_found:
        errors.append("Missing VCF metadata/header.")

    if not column_header_found:
        errors.append("Missing #CHROM column header.")

    if variant_count == 0:
        warnings.append("No variant records were found.")

    return {
        "valid": len(errors) == 0,
        "variant_count": variant_count,
        "errors": errors,
        "warnings": warnings
    }


if __name__ == "__main__":

    file_path = "data/sample/sample.vcf"

    result = validate_vcf(file_path)

    print("\nVCF VALIDATION RESULT")
    print("---------------------")

    print(f"Valid: {result['valid']}")
    print(f"Variants: {result['variant_count']}")

    if result["errors"]:

        print("\nErrors:")

        for error in result["errors"]:
            print(f"- {error}")

    if result["warnings"]:

        print("\nWarnings:")

        for warning in result["warnings"]:
            print(f"- {warning}")