from src.models.variant_models import (
    NormalizedVariant,
    VariantCoordinates,
)

from src.identifiers.variant_ids import (
    build_gnomad_variant_id,
    build_variant_key,
    build_spdi,
    build_hgvs_genomic,
)

from src.identifiers.resolver import (
    resolve_variant_identifiers,
)


def create_test_variant():

    return NormalizedVariant(

        coordinates=VariantCoordinates(

            chromosome="12",

            position=25245350,

            reference="C",

            alternate="G",

            genome_build="GRCh38",
        )
    )


def test_gnomad_variant_id():

    variant = create_test_variant()

    result = build_gnomad_variant_id(
        variant
    )

    assert result == (
        "12-25245350-C-G"
    )


def test_variant_key():

    variant = create_test_variant()

    result = build_variant_key(
        variant
    )

    assert result == (
        "GRCh38:12:25245350:C:G"
    )


def test_spdi():

    variant = create_test_variant()

    result = build_spdi(
        variant
    )

    assert result == (
        "NC_000012.12:"
        "25245349:C:G"
    )


def test_hgvs_genomic():

    variant = create_test_variant()

    result = build_hgvs_genomic(
        variant
    )

    assert result == (
        "NC_000012.12:"
        "g.25245350C>G"
    )


def test_identifier_resolution():

    variant = create_test_variant()

    result = (
        resolve_variant_identifiers(
            variant
        )
    )

    assert (
        result["variant_key"]
        == "GRCh38:12:25245350:C:G"
    )

    assert (
        result["gnomad_variant_id"]
        == "12-25245350-C-G"
    )

    assert (
        result["spdi"]
        == "NC_000012.12:"
        "25245349:C:G"
    )

    assert (
        "NC_000012.12:"
        "g.25245350C>G"
        in result["hgvs"]["genomic"]
    )