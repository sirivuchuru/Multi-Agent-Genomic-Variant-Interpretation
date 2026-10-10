from src.retrieval.semantic_rag import (
    SemanticLiteratureRAG,
)


def test_semantic_retrieval(tmp_path):

    db_path = str(
        tmp_path / "literature_db"
    )

    rag = SemanticLiteratureRAG(
        db_path=db_path
    )

    documents = [
        {
            "document_id": "kras_001",
            "text": (
                "KRAS G12A is a missense mutation "
                "that affects RAS signaling and "
                "has been reported in colorectal cancer."
            ),
            "metadata": {
                "pmid": "111",
                "source": "PubMed",
                "title": "KRAS G12A in colorectal cancer",
            },
        },
        {
            "document_id": "brca_001",
            "text": (
                "BRCA1 is involved in DNA repair "
                "through homologous recombination."
            ),
            "metadata": {
                "pmid": "222",
                "source": "PubMed",
                "title": "BRCA1 and DNA repair",
            },
        },
    ]

    rag.add_documents(documents)

    results = rag.retrieve(
        query="KRAS G12A colorectal cancer",
        top_k=1,
    )

    assert len(results) == 1

    assert results[0]["document_id"] == "kras_001"

    assert results[0]["pmid"] == "111"

    assert (
        results[0]["source"]
        == "PubMed"
    )

    assert (
        results[0]["similarity_score"]
        is not None
    )