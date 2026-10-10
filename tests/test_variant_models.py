from src.models.variant_models import (
    NormalizedVariant,
    VariantCoordinates,
)


def test_normalized_variant():

    variant = NormalizedVariant(
        coordinates=VariantCoordinates(
            chromosome="12",
            position=25245350,
            reference="C",
            alternate="G",
            genome_build="GRCh38",
        )
    )

    assert variant.coordinates.chromosome == "12"

    assert variant.coordinates.position == 25245350

    assert variant.coordinates.reference == "C"

    assert variant.coordinates.alternate == "G"

    assert variant.coordinates.genome_build == "GRCh38"

    assert (
        variant.variant_key
        == "GRCh38:12:25245350:C:G"
    )

    assert (
        variant.gnomad_variant_id
        == "12-25245350-C-G"
    )