from src.evidence.literature_evidence import (
    create_literature_evidence_units,
)


def test_create_literature_evidence_units():
    retrieved_documents = [
        {
            "document_id": "pubmed_41300966_chunk_0",
            "pmid": "41300966",
            "title": (
                "KRAS G12A Identifies a High-Risk "
                "Subset in Resected Stage II-III "
                "Colorectal Cancer."
            ),
            "text": "KRAS G12A was evaluated...",
            "url": (
                "https://pubmed.ncbi.nlm.nih.gov/41300966/"
            ),
            "similarity_score": 0.44,
        }
    ]

    evidence = create_literature_evidence_units(
        retrieved_documents
    )

    assert len(evidence) == 1

    unit = evidence[0]

    assert unit["source"] == "PubMed"
    assert unit["evidence_type"] == "LITERATURE"
    assert unit["publication"]["pmid"] == "41300966"
    assert unit["semantic_similarity"] == 0.44
    assert unit["relevance_score"] == 0.44
    