from src.retrieval.structured_rag import retrieve_clinvar_evidence


def test_clinvar_retrieval():
    result = retrieve_clinvar_evidence("rs121913529")

    assert result["source"] == "ClinVar"
    assert result["status"] == "FOUND"

    evidence = result["evidence"]

    assert evidence is not None
    assert evidence["source"] == "ClinVar"

    assert "variant" in evidence
    assert "gene" in evidence
    assert "classifications" in evidence
    assert "rcv_records" in evidence