from .parser import parse_vcf
from .validator import validate_vcf
from .normalizer import normalize_variant


def process_vcf(file_path):
    """
    Complete VCF preprocessing pipeline.

    Steps:
        1. Validate VCF
        2. Parse VCF
        3. Normalize variants
    """

    print("\n==============================")
    print("VCF PROCESSING PIPELINE")
    print("==============================")

    # Step 1: Validate
    print("\n[1] Validating VCF...")

    validation_result = validate_vcf(file_path)

    if not validation_result["valid"]:

        print("VCF validation failed.")

        for error in validation_result["errors"]:
            print(f"ERROR: {error}")

        return None

    print(
        f"Validation successful. "
        f"{validation_result['variant_count']} variant(s) found."
    )

    # Step 2: Parse
    print("\n[2] Parsing VCF...")

    variants = parse_vcf(file_path)

    print(f"Parsed {len(variants)} variant(s).")

    # Step 3: Normalize
    print("\n[3] Normalizing variants...")

    normalized_variants = []

    for variant in variants:

        normalized = normalize_variant(variant)

        normalized_variants.append(normalized)

    print(
        f"Normalized {len(normalized_variants)} variant(s)."
    )

    return normalized_variants


if __name__ == "__main__":

    file_path = "data/sample/sample.vcf"

    variants = process_vcf(file_path)

    if variants:

        print("\n==============================")
        print("FINAL NORMALIZED VARIANTS")
        print("==============================")

        for variant in variants:

            print("\nVariant:")

            for key, value in variant.items():

                print(f"  {key}: {value}")