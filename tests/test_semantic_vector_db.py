from src.retrieval.semantic_rag import (
    SemanticLiteratureRAG,
)


def test_vector_database_can_store_and_search(
    tmp_path,
):
    db_path = str(
        tmp_path / "literature_vector_db"
    )

    rag = SemanticLiteratureRAG(
        db_path=db_path
    )

    documents = [
        {
            "document_id": "pubmed_001_chunk_0",
            "text": (
                "KRAS mutations are frequently "
                "observed in human cancers and "
                "can affect RAS signaling."
            ),
            "metadata": {
                "pmid": "001",
                "source": "PubMed",
                "title": "KRAS mutations in cancer",
            },
        },
        {
            "document_id": "pubmed_002_chunk_0",
            "text": (
                "BRCA1 plays an important role "
                "in homologous recombination and "
                "DNA repair."
            ),
            "metadata": {
                "pmid": "002",
                "source": "PubMed",
                "title": "BRCA1 and DNA repair",
            },
        },
    ]

    inserted = rag.add_documents(
        documents
    )

    assert inserted == 2
    assert rag.count() == 2

    results = rag.search(
        "KRAS mutation and cancer",
        top_k=1,
    )

    assert len(results["ids"][0]) == 1

    assert (
        results["ids"][0][0]
        == "pubmed_001_chunk_0"
    )