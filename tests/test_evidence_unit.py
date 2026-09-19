from src.retrieval.structured_rag import (
    retrieve_clinvar_evidence
)

from src.evidence.evidence_unit import (
    create_clinvar_evidence_units
)


def test_clinvar_evidence_units():

    result = retrieve_clinvar_evidence(
        "rs121913529"
    )

    assert result["status"] == "FOUND"

    evidence = result["evidence"]

    units = create_clinvar_evidence_units(
        evidence
    )

    assert len(units) > 0

    first_unit = units[0]

    assert first_unit["source"] == "ClinVar"

    assert "variant" in first_unit
    assert "gene" in first_unit
    assert "rcv" in first_unit
    assert "condition" in first_unit
    assert "classification" in first_unit

    assert first_unit["rcv"]["accession"] is not None

    assert first_unit["condition"]["name"] is not None