from pathlib import Path

import pytest

from src.vcf.biopython_utils import (
    ReferenceGenome,
)


REFERENCE_PATH = (
    Path(__file__).parent
    / "data"
    / "test_reference.fa"
)


def test_reference_loads():

    reference = ReferenceGenome(
        REFERENCE_PATH
    )

    contigs = (
        reference.available_contigs()
    )

    assert "12" in contigs
    assert "1" in contigs


def test_get_base():

    reference = ReferenceGenome(
        REFERENCE_PATH
    )

    base = reference.get_base(
        "12",
        1,
    )

    assert base == "A"


def test_get_sequence():

    reference = ReferenceGenome(
        REFERENCE_PATH
    )

    sequence = reference.get_sequence(
        "12",
        1,
        10,
    )

    assert sequence == (
        "AAAAAAAAAA"
    )


def test_chromosome_resolution():

    reference = ReferenceGenome(
        REFERENCE_PATH
    )

    assert (
        reference.resolve_contig(
            "12"
        )
        == "12"
    )


def test_reference_validation():

    reference = ReferenceGenome(
        REFERENCE_PATH
    )

    result = (
        reference.validate_reference_allele(
            "12",
            50,
            "A",
        )
    )

    assert result is True


def test_reference_mismatch():

    reference = ReferenceGenome(
        REFERENCE_PATH
    )

    result = (
        reference.validate_reference_allele(
            "12",
            50,
            "C",
        )
    )

    assert result is False


def test_sequence_context():

    reference = ReferenceGenome(
        REFERENCE_PATH
    )

    context = (
        reference.get_context(
            "12",
            50,
            flank=5,
        )
    )

    assert len(context) == 11

    assert context == (
        "AAAAAAAAAAA"
    )


def test_missing_chromosome():

    reference = ReferenceGenome(
        REFERENCE_PATH
    )

    with pytest.raises(
        ValueError,
        match="not found",
    ):

        reference.get_base(
            "99",
            1,
        )