import pytest

from src.vcf.normalizer import (
    normalize_variant_record,
)


def test_invalid_variant_is_rejected():

    variant = {
        "chromosome": "chr99",
        "position": 0,
        "id": ".",
        "reference": "Z",
        "alternate": "G",
        "info": "",
        "genome_build": "GRCh38",
    }

    with pytest.raises(
        ValueError,
        match="Variant validation failed"
    ):
        normalize_variant_record(
            variant
        )