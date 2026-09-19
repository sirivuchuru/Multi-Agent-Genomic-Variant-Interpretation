from typing import Dict, Any, List


PATHOGENIC_CLASSES = {
    "Pathogenic",
    "Likely pathogenic",
    "Pathogenic/Likely pathogenic",
}

BENIGN_CLASSES = {
    "Benign",
    "Likely benign",
    "Benign/Likely benign",
}


def normalize_classification(
    classification: str | None
) -> str | None:
    """
    Normalize ClinVar classification labels
    for comparison.

    This does not change the original evidence.
    It only creates a normalized comparison label.
    """

    if classification is None:
        return None

    classification = classification.strip()

    if classification in PATHOGENIC_CLASSES:
        return "PATHOGENIC"

    if classification in BENIGN_CLASSES:
        return "BENIGN"

    if classification == "Conflicting classifications of pathogenicity":
        return "CONFLICTING"

    return "OTHER"


def detect_classification_conflict(
    evidence_units: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Detect whether evidence units contain
    incompatible pathogenicity classifications.

    The function does not decide which classification
    is correct.
    """

    classifications = []

    for unit in evidence_units:

        classification = unit.get(
            "classification"
        )

        normalized = normalize_classification(
            classification
        )

        if normalized is not None:

            classifications.append({
                "evidence_id": unit.get(
                    "evidence_id"
                ),
                "classification": classification,
                "normalized_classification": normalized,
                "condition": unit.get(
                    "condition",
                    {}
                ).get("name"),
                "review_status": unit.get(
                    "review_status"
                ),
            })

    normalized_classes = {
        item["normalized_classification"]
        for item in classifications
    }

    has_pathogenic = (
        "PATHOGENIC"
        in normalized_classes
    )

    has_benign = (
        "BENIGN"
        in normalized_classes
    )

    conflict_detected = (
        has_pathogenic
        and has_benign
    )

    return {
        "conflict_detected": conflict_detected,
        "classification_groups": sorted(
            normalized_classes
        ),
        "evidence_count": len(
            classifications
        ),
        "classifications": classifications,
    }