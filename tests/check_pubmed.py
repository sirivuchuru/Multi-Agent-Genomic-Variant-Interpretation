from src.literature.pubmed_client import PubMedClient


def main():
    client = PubMedClient(
        email="siri202008@gmail.com"
    )

    query = '"KRAS" AND "G12A"'

    articles = client.search_and_fetch(
        query=query,
        max_results=3,
    )

    print(f"Articles found: {len(articles)}")

    for article in articles:
        print("\n-----------------------------")
        print("PMID:", article["pmid"])
        print("Title:", article["title"])
        print("Journal:", article["journal"])
        print("Year:", article["publication_date"])
        print("Abstract:", article["abstract"][:500])


if __name__ == "__main__":
    main()