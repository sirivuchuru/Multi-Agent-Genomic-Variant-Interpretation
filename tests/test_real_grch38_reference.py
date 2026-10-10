from pathlib import Path

import pytest

from src.vcf.biopython_utils import (
    ReferenceGenome,
)


PROJECT_ROOT = (
    Path(__file__).resolve().parents[1]
)


REFERENCE_DIR = (
    PROJECT_ROOT
    / "data"
    / "reference"
    / "GRCh38"
)


@pytest.fixture
def reference():

    if not REFERENCE_DIR.exists():

        pytest.skip(
            "GRCh38 reference directory "
            "not available"
        )

    return ReferenceGenome(
        REFERENCE_DIR
    )


def test_grch38_chromosome_12_exists(
    reference,
):

    contig = (
        reference.resolve_contig(
            "12"
        )
    )

    assert contig is not None


def test_kras_reference_base(
    reference,
):

    base = reference.get_base(
        "12",
        25245350,
    )

    assert base == "C"


def test_kras_reference_allele(
    reference,
):

    result = (
        reference.validate_reference_allele(
            "12",
            25245350,
            "C",
        )
    )

    assert result is True


def test_wrong_reference_is_rejected(
    reference,
):

    result = (
        reference.validate_reference_allele(
            "12",
            25245350,
            "A",
        )
    )

    assert result is False


def test_kras_sequence_context(
    reference,
):

    context = (
        reference.get_context(
            "12",
            25245350,
            flank=10,
        )
    )

    assert len(context) == 21