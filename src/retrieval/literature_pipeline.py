from typing import Any, Dict, List

from src.literature.pubmed_client import PubMedClient
from src.retrieval.semantic_rag import SemanticLiteratureRAG


class LiteratureIngestionPipeline:
    """
    Pipeline:

        PubMed
          ↓
        Articles
          ↓
        Text chunks
          ↓
        Embeddings
          ↓
        Persistent ChromaDB
    """

    def __init__(
        self,
        email: str = "research@example.com",
        db_path: str = "data/vector_db/literature",
        collection_name: str = "pubmed_literature",
        embedding_model: str = "all-MiniLM-L6-v2",
    ):
        self.pubmed = PubMedClient(
            email=email
        )

        self.vector_db = SemanticLiteratureRAG(
            db_path=db_path,
            collection_name=collection_name,
            embedding_model=embedding_model,
        )

    # ---------------------------------------------------------
    # Chunking
    # ---------------------------------------------------------

    def chunk_article(
        self,
        article: Dict[str, Any],
        max_chars: int = 1200,
    ) -> List[Dict[str, Any]]:
        """
        Convert one article into text chunks.

        Each chunk contains enough metadata to trace it
        back to the original PubMed article.
        """

        pmid = article["pmid"]
        title = article.get("title", "")
        abstract = article.get("abstract", "")

        full_text = (
            f"Title: {title}\n\n"
            f"Abstract: {abstract}"
        ).strip()

        if not full_text:
            return []

        chunks = []

        start = 0
        chunk_number = 0

        while start < len(full_text):

            end = start + max_chars

            chunk_text = full_text[
                start:end
            ].strip()

            if chunk_text:

                chunks.append({
                    "document_id": (
                        f"pubmed_{pmid}_"
                        f"chunk_{chunk_number}"
                    ),
                    "text": chunk_text,
                    "metadata": {
                        "pmid": pmid,
                        "source": "PubMed",
                        "title": title,
                        "journal": article.get(
                            "journal"
                        ),
                        "publication_date": article.get(
                            "publication_date"
                        ),
                        "url": article.get(
                            "url"
                        ),
                        "chunk_number": chunk_number,
                    },
                })

            start = end
            chunk_number += 1

        return chunks

    # ---------------------------------------------------------
    # Article ingestion
    # ---------------------------------------------------------

    def ingest_articles(
        self,
        articles: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """
        Chunk and store PubMed articles in ChromaDB.
        """

        all_chunks = []

        for article in articles:

            chunks = self.chunk_article(
                article
            )

            all_chunks.extend(chunks)

        inserted = self.vector_db.add_documents(
            all_chunks
        )

        return {
            "articles_received": len(
                articles
            ),
            "chunks_created": len(
                all_chunks
            ),
            "chunks_inserted": inserted,
            "vector_count": self.vector_db.count(),
        }

    # ---------------------------------------------------------
    # PubMed → ChromaDB
    # ---------------------------------------------------------

    def ingest_query(
        self,
        query: str,
        max_results: int = 10,
    ) -> Dict[str, Any]:
        """
        Search PubMed and ingest the resulting
        literature into ChromaDB.
        """

        articles = self.pubmed.search_and_fetch(
            query=query,
            max_results=max_results,
        )

        result = self.ingest_articles(
            articles
        )

        result["query"] = query

        return result