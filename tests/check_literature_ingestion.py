from src.retrieval.literature_pipeline import (
    LiteratureIngestionPipeline,
)


def main():

    pipeline = LiteratureIngestionPipeline(
        email="siri202008@gmail.com"
    )

    query = '"KRAS" AND "G12A"'

    result = pipeline.ingest_query(
        query=query,
        max_results=3,
    )

    print("\n================================")
    print("Literature ingestion complete")
    print("================================")

    print(
        "Query:",
        result["query"]
    )

    print(
        "Articles received:",
        result["articles_received"]
    )

    print(
        "Chunks created:",
        result["chunks_created"]
    )

    print(
        "Chunks inserted:",
        result["chunks_inserted"]
    )

    print(
        "Total vectors:",
        result["vector_count"]
    )


if __name__ == "__main__":
    main()