from src.vcf.validator import (
    validate_variant,
    determine_variant_type,
    normalize_chromosome,
)


def test_valid_snv():

    result = validate_variant(
        chromosome="chr12",
        position=25245350,
        reference="C",
        alternate="G",
        genome_build="GRCh38",
    )

    assert result["valid"] is True

    assert (
        result["normalized_chromosome"]
        == "12"
    )

    assert (
        result["variant_type"]
        == "SNV"
    )

    assert result["errors"] == []


def test_chromosome_normalization():

    assert (
        normalize_chromosome("chr12")
        == "12"
    )

    assert (
        normalize_chromosome("Chr12")
        == "12"
    )

    assert (
        normalize_chromosome("12")
        == "12"
    )


def test_invalid_chromosome():

    result = validate_variant(
        chromosome="chr99",
        position=25245350,
        reference="C",
        alternate="G",
        genome_build="GRCh38",
    )

    assert result["valid"] is False

    assert any(
        "chromosome" in error.lower()
        for error in result["errors"]
    )


def test_invalid_position():

    result = validate_variant(
        chromosome="12",
        position=0,
        reference="C",
        alternate="G",
        genome_build="GRCh38",
    )

    assert result["valid"] is False

    assert any(
        "position" in error.lower()
        for error in result["errors"]
    )


def test_invalid_reference():

    result = validate_variant(
        chromosome="12",
        position=25245350,
        reference="Z",
        alternate="G",
        genome_build="GRCh38",
    )

    assert result["valid"] is False

    assert any(
        "reference" in error.lower()
        for error in result["errors"]
    )


def test_invalid_alternate():

    result = validate_variant(
        chromosome="12",
        position=25245350,
        reference="C",
        alternate="Z",
        genome_build="GRCh38",
    )

    assert result["valid"] is False

    assert any(
        "alternate" in error.lower()
        for error in result["errors"]
    )


def test_invalid_genome_build():

    result = validate_variant(
        chromosome="12",
        position=25245350,
        reference="C",
        alternate="G",
        genome_build="GRCh36",
    )

    assert result["valid"] is False

    assert any(
        "genome build" in error.lower()
        for error in result["errors"]
    )


def test_no_change():

    result = validate_variant(
        chromosome="12",
        position=25245350,
        reference="C",
        alternate="C",
        genome_build="GRCh38",
    )

    assert result["valid"] is False

    assert (
        result["variant_type"]
        == "NO_CHANGE"
    )


def test_variant_types():

    assert (
        determine_variant_type("C", "G")
        == "SNV"
    )

    assert (
        determine_variant_type("C", "CG")
        == "INSERTION"
    )

    assert (
        determine_variant_type("CG", "C")
        == "DELETION"
    )