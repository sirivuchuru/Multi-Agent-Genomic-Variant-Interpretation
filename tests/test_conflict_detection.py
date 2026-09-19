from src.retrieval.structured_rag import (
    retrieve_clinvar_evidence
)

from src.evidence.evidence_unit import (
    create_clinvar_evidence_units
)

from src.evidence.conflict_detection import (
    detect_classification_conflict
)


def test_clinvar_conflict_detection():

    result = retrieve_clinvar_evidence(
        "rs121913529"
    )

    assert result["status"] == "FOUND"

    evidence = result["evidence"]

    units = create_clinvar_evidence_units(
        evidence
    )

    conflict_result = (
        detect_classification_conflict(
            units
        )
    )

    assert "conflict_detected" in conflict_result

    assert (
        conflict_result["evidence_count"]
        > 0
    )

    assert (
        "classifications"
        in conflict_result
    )