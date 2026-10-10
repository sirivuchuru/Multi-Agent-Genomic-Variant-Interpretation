from src.retrieval.structured_rag import (
    retrieve_gnomad_evidence
)


def test_gnomad_retrieval():

    result = retrieve_gnomad_evidence(
        "12-25245350-C-G"
    )

    assert result["status"] == "FOUND"

    assert result["source"] == "gnomAD"

    variant = result["variant"]

    assert variant["variant_id"] == (
        "12-25245350-C-G"
    )

    assert variant["reference_genome"] == (
        "GRCh38"
    )

    assert variant["chromosome"] == "12"

    assert variant["position"] == 25245350

    assert variant["reference"] == "C"

    assert variant["alternate"] == "G"

    assert "exome" in result

    assert result["exome"] is not None