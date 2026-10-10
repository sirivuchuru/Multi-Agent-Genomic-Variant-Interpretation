from typing import Any, Dict, List


def create_literature_evidence_units(
    retrieved_documents: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Convert semantic literature retrieval results
    into standardized evidence units.
    """

    evidence_units = []

    for document in retrieved_documents:
        pmid = document.get("pmid")

        if not pmid:
            continue

        similarity = document.get(
            "similarity_score"
        )

        evidence_unit = {
            "evidence_id": f"pubmed_{pmid}",
            "source": "PubMed",
            "evidence_type": "LITERATURE",
            "evidence_text": document.get(
                "text",
                ""
            ),
            "classification": None,
            "condition": {
                "name": None,
                "id": None,
            },
            "review_status": None,
            "publication": {
                "pmid": pmid,
                "title": document.get(
                    "title"
                ),
                "url": document.get(
                    "url"
                ),
            },
            "semantic_similarity": similarity,
            "source_reliability": None,
            "evidence_strength": None,
            "relevance_score": similarity,
            "conflict_score": None,
        }

        evidence_units.append(
            evidence_unit
        )

    return evidence_units