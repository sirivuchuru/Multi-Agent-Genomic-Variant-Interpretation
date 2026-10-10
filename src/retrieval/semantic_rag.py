from typing import Any, Dict, List

import chromadb
from sentence_transformers import SentenceTransformer


class SemanticLiteratureRAG:
    """
    Persistent semantic literature retrieval system.

    Pipeline:

        Text
          ↓
        Embedding
          ↓
        ChromaDB
          ↓
        Semantic similarity retrieval
    """

    def __init__(
        self,
        db_path: str = "data/vector_db/literature",
        collection_name: str = "pubmed_literature",
        embedding_model: str = "all-MiniLM-L6-v2",
    ):
        self.model = SentenceTransformer(
            embedding_model
        )

        self.client = chromadb.PersistentClient(
            path=db_path
        )

        self.collection = (
            self.client.get_or_create_collection(
                name=collection_name
            )
        )

    def count(self) -> int:
        """Return number of stored literature chunks."""

        return self.collection.count()

    def add_document(
        self,
        document_id: str,
        text: str,
        metadata: Dict[str, Any],
    ) -> None:
        """Embed and store one literature chunk."""

        embedding = self.model.encode(
            text,
            normalize_embeddings=True,
        ).tolist()

        self.collection.upsert(
            ids=[document_id],
            documents=[text],
            embeddings=[embedding],
            metadatas=[metadata],
        )

    def add_documents(
        self,
        documents: List[Dict[str, Any]],
    ) -> int:
        """Embed and store multiple literature chunks."""

        if not documents:
            return 0

        ids = [
            document["document_id"]
            for document in documents
        ]

        texts = [
            document["text"]
            for document in documents
        ]

        metadatas = [
            document["metadata"]
            for document in documents
        ]

        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False,
        ).tolist()

        self.collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

        return len(documents)

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """
        Perform semantic similarity search.

        Returns the raw ChromaDB result.
        """

        if self.collection.count() == 0:
            return {
                "ids": [[]],
                "documents": [[]],
                "metadatas": [[]],
                "distances": [[]],
            }

        query_embedding = self.model.encode(
            query,
            normalize_embeddings=True,
        ).tolist()

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=min(
                top_k,
                self.collection.count(),
            ),
        )

        return results

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve semantically relevant literature.

        Multiple chunks from the same publication are
        grouped together. Only the highest-scoring chunk
        from each publication is returned.
        """

        results = self.search(
            query=query,
            top_k=max(top_k * 3, top_k),
        )

        documents = results.get(
            "documents",
            [[]],
        )[0]

        metadatas = results.get(
            "metadatas",
            [[]],
        )[0]

        distances = results.get(
            "distances",
            [[]],
        )[0]

        ids = results.get(
            "ids",
            [[]],
        )[0]

        best_by_pmid = {}

        for i in range(len(documents)):

            distance = (
                distances[i]
                if i < len(distances)
                else None
            )

            similarity = (
                1.0 - distance
                if distance is not None
                else None
            )

            metadata = (
                metadatas[i]
                if i < len(metadatas)
                else {}
            )

            pmid = metadata.get("pmid")

            result = {
                "document_id": ids[i],
                "text": documents[i],
                "metadata": metadata,
                "distance": distance,
                "similarity_score": similarity,
                "pmid": pmid,
                "title": metadata.get("title"),
                "source": metadata.get("source"),
                "url": metadata.get("url"),
                "chunk_number": metadata.get(
                    "chunk_number"
                ),
            }

            # Use document ID if PMID is unavailable.
            grouping_key = (
                pmid
                if pmid
                else ids[i]
            )

            # Keep the highest similarity chunk.
            if (
                grouping_key not in best_by_pmid
                or similarity
                > best_by_pmid[
                    grouping_key
                ]["similarity_score"]
            ):
                best_by_pmid[
                    grouping_key
                ] = result

        retrieved = list(
            best_by_pmid.values()
        )

        retrieved.sort(
            key=lambda item: (
                item["similarity_score"]
                if item["similarity_score"]
                is not None
                else float("-inf")
            ),
            reverse=True,
        )

        return retrieved[:top_k]