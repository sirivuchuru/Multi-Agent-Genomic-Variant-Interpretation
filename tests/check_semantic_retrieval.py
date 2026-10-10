from src.retrieval.semantic_rag import (
    SemanticLiteratureRAG,
)


def main():

    rag = SemanticLiteratureRAG(
        db_path="data/vector_db/literature"
    )

    print()
    print("==============================")
    print("Semantic Literature Retrieval")
    print("==============================")

    print(
        "Stored vectors:",
        rag.count()
    )

    query = (
        "KRAS G12A colorectal cancer "
        "clinical significance"
    )

    print()
    print("Query:")
    print(query)

    results = rag.retrieve(
        query=query,
        top_k=5,
    )

    print()
    print("Retrieved documents:")
    print("==============================")

    for index, result in enumerate(
        results,
        start=1,
    ):

        print()
        print(f"Result {index}")
        print("------------------------------")

        print(
            "PMID:",
            result["pmid"]
        )

        print(
            "Title:",
            result["title"]
        )

        print(
            "Similarity:",
            result["similarity_score"]
        )

        print(
            "Text:"
        )

        print(
            result["text"][:800]
        )


if __name__ == "__main__":
    main()