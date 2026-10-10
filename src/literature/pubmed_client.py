from typing import Any, Dict, List, Optional

from Bio import Entrez


class PubMedClient:
    """
    Client for retrieving biomedical literature from PubMed.
    """

    def __init__(
        self,
        email: str = "research@example.com",
        tool: str = "multi_agent_variant_interpreter",
    ):
        Entrez.email = email
        Entrez.tool = tool

    def search(
        self,
        query: str,
        max_results: int = 10,
    ) -> List[str]:
        """
        Search PubMed and return PMIDs.
        """

        handle = Entrez.esearch(
            db="pubmed",
            term=query,
            retmax=max_results,
            sort="relevance",
        )

        record = Entrez.read(handle)
        handle.close()

        return list(record.get("IdList", []))

    def fetch_articles(
        self,
        pmids: List[str],
    ) -> List[Dict[str, Any]]:
        """
        Fetch PubMed articles using PMIDs.
        """

        if not pmids:
            return []

        handle = Entrez.efetch(
            db="pubmed",
            id=",".join(pmids),
            retmode="xml",
        )

        records = Entrez.read(handle)
        handle.close()

        articles = []

        for article in records.get(
            "PubmedArticle",
            [],
        ):
            parsed = self._parse_article(article)

            if parsed:
                articles.append(parsed)

        return articles

    def search_and_fetch(
        self,
        query: str,
        max_results: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Search PubMed and fetch the resulting articles.
        """

        pmids = self.search(
            query=query,
            max_results=max_results,
        )

        return self.fetch_articles(pmids)

    def _parse_article(
        self,
        article: Dict[str, Any],
    ) -> Optional[Dict[str, Any]]:
        """
        Convert a PubMed XML record into a simple dictionary.
        """

        medline = article.get(
            "MedlineCitation"
        )

        if medline is None:
            return None

        pmid = str(
            medline.get("PMID", "")
        )

        article_data = medline.get(
            "Article",
            {},
        )

        # -----------------------------
        # Title
        # -----------------------------

        title = str(
            article_data.get(
                "ArticleTitle",
                "",
            )
        )

        # -----------------------------
        # Abstract
        # -----------------------------

        abstract_parts = []

        abstract = article_data.get(
            "Abstract"
        )

        if abstract is not None:

            for item in abstract.get(
                "AbstractText",
                [],
            ):
                text = str(item)

                label = getattr(
                    item,
                    "attributes",
                    {},
                ).get("Label")

                if label:
                    text = (
                        f"{label}: {text}"
                    )

                abstract_parts.append(
                    text
                )

        abstract_text = " ".join(
            abstract_parts
        ).strip()

        # -----------------------------
        # Journal
        # -----------------------------

        journal = article_data.get(
            "Journal",
            {},
        )

        journal_title = str(
            journal.get(
                "Title",
                "",
            )
        )

        # -----------------------------
        # Authors
        # -----------------------------

        authors = []

        author_list = article_data.get(
            "AuthorList",
            [],
        )

        for author in author_list:

            last_name = author.get(
                "LastName"
            )

            initials = author.get(
                "Initials"
            )

            if last_name:

                name = str(last_name)

                if initials:
                    name += f" {initials}"

                authors.append(name)

        # -----------------------------
        # Publication date
        # -----------------------------

        publication_date = None

        pub_date = (
            journal
            .get("JournalIssue", {})
            .get("PubDate", {})
        )

        if pub_date:

            publication_date = str(
                pub_date.get(
                    "Year",
                    pub_date.get(
                        "MedlineDate",
                        "",
                    ),
                )
            )

        # -----------------------------
        # Ignore empty records
        # -----------------------------

        if not title and not abstract_text:
            return None

        return {
            "pmid": pmid,
            "title": title,
            "abstract": abstract_text,
            "journal": journal_title,
            "authors": authors,
            "publication_date": publication_date,
            "url": (
                "https://pubmed.ncbi.nlm.nih.gov/"
                f"{pmid}/"
            ),
        }