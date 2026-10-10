from pathlib import Path

import pytest

from src.vcf.biopython_utils import (
    ReferenceGenome,
)

from src.vcf.reference_normalizer import (
    reference_aware_normalize,
)


REFERENCE_PATH = (
    Path(__file__).parent
    / "data"
    / "test_reference.fa"
)


def create_variant():

    return {
        "chromosome": "12",
        "position": 50,
        "reference": "A",
        "alternate": "G",
        "genome_build": "GRCh38",
        "id": ".",
        "info": "",
    }


def test_reference_aware_normalization():

    reference = ReferenceGenome(
        REFERENCE_PATH
    )

    variant = create_variant()

    result = (
        reference_aware_normalize(
            variant,
            reference,
        )
    )

    assert (
        result[
            "reference_validation"
        ][
            "reference_match"
        ]
        is True
    )

    assert (
        result[
            "reference_validation"
        ][
            "validated_against_reference"
        ]
        is True
    )

    assert (
        "reference_context"
        in result
    )

    assert len(
        result["reference_context"]
    ) == 21


def test_reference_mismatch_is_rejected():

    reference = ReferenceGenome(
        REFERENCE_PATH
    )

    variant = create_variant()

    variant[
        "reference"
    ] = "C"

    with pytest.raises(
        ValueError,
        match="does not match",
    ):

        reference_aware_normalize(
            variant,
            reference,
        )