from src.retrieval.literature_pipeline import (
    LiteratureIngestionPipeline,
)


def test_article_chunking():
    pipeline = LiteratureIngestionPipeline(
        db_path="test_vector_db"
    )

    article = {
        "pmid": "123456",
        "title": "KRAS G12A mutation",
        "abstract": (
            "KRAS G12A is a recurrent mutation observed in several cancers. "
            "This variant is particularly common in colorectal and pancreatic "
            "adenocarcinomas, where it heavily influences tumor progression "
            "and resistance to targeted therapies. Recent studies indicate "
            "that novel inhibitors might effectively target this specific allele."
        ),
        "journal": "Test Journal",
        "publication_date": "2025",
        "url": "https://pubmed.ncbi.nlm.nih.gov/123456/",
    }

    chunks = pipeline.chunk_article(
        article,
        max_chars=100,
    )

    assert len(chunks) > 1

    assert (
        chunks[0]["metadata"]["pmid"]
        == "123456"
    )

    assert (
        chunks[0]["metadata"]["source"]
        == "PubMed"
    )

    assert (
        chunks[0]["document_id"]
        == "pubmed_123456_chunk_0"
    )