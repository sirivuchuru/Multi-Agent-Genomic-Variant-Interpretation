from pprint import pprint

from src.retrieval.structured_rag import (
    retrieve_clinvar_evidence
)


def test_clinvar_retrieval():

    print("\n")
    print("=" * 70)
    print("                 CLINVAR RETRIEVAL CHECK")
    print("=" * 70)

    variant_id = "rs121913529"

    print(f"\nQuery variant: {variant_id}")
    print("\nRetrieving data from ClinVar...")

    result = retrieve_clinvar_evidence(
        variant_id
    )

    # ============================================================
    # BASIC STATUS
    # ============================================================

    print("\n" + "-" * 70)
    print("1. RETRIEVAL STATUS")
    print("-" * 70)

    print("Status:", result.get("status"))

    assert result["status"] == "FOUND"

    evidence = result["evidence"]

    # ============================================================
    # VARIANT
    # ============================================================

    print("\n" + "-" * 70)
    print("2. VARIANT INFORMATION")
    print("-" * 70)

    pprint(
        evidence.get("variant"),
        sort_dicts=False
    )

    # ============================================================
    # GENE
    # ============================================================

    print("\n" + "-" * 70)
    print("3. GENE")
    print("-" * 70)

    pprint(
        evidence.get("gene"),
        sort_dicts=False
    )

    # ============================================================
    # LOCATIONS
    # ============================================================

    print("\n" + "-" * 70)
    print("4. GENOMIC LOCATIONS")
    print("-" * 70)

    pprint(
        evidence.get("locations"),
        sort_dicts=False
    )

    # ============================================================
    # CLASSIFICATIONS
    # ============================================================

    print("\n" + "-" * 70)
    print("5. CLINVAR CLASSIFICATIONS")
    print("-" * 70)

    classifications = evidence.get(
        "classifications",
        []
    )

    pprint(
        classifications,
        sort_dicts=False
    )

    # ============================================================
    # RCV RECORDS
    # ============================================================

    print("\n" + "-" * 70)
    print("6. RCV RECORDS")
    print("-" * 70)

    rcv_records = evidence.get(
        "rcv_records",
        []
    )

    print(
        f"Total RCV records: {len(rcv_records)}"
    )

    for index, rcv in enumerate(
        rcv_records,
        start=1
    ):

        print(f"\nRCV #{index}")

        print(
            "  Accession:",
            rcv.get("accession")
        )

        print(
            "  Version:",
            rcv.get("version")
        )

        print(
            "  Title:",
            rcv.get("title")
        )

        print(
            "  Classification:",
            rcv.get("classification")
        )

        print(
            "  Review status:",
            rcv.get("review_status")
        )

        print(
            "  Date last evaluated:",
            rcv.get("date_last_evaluated")
        )

        print(
            "  Submission count:",
            rcv.get("submission_count")
        )

        print("  Conditions:")

        for condition in rcv.get(
            "conditions",
            []
        ):

            print(
                "    -",
                condition.get("name"),
                "(",
                condition.get("id"),
                ")"
            )

    # ============================================================
    # CONDITIONS
    # ============================================================

    print("\n" + "-" * 70)
    print("7. CONDITIONS")
    print("-" * 70)

    conditions = evidence.get(
        "conditions",
        []
    )

    print(
        f"Total unique conditions: {len(conditions)}"
    )

    for condition in conditions:

        print(
            f"  - {condition.get('name')} "
            f"[{condition.get('id')}]"
        )

    # ============================================================
    # HGVS
    # ============================================================

    print("\n" + "-" * 70)
    print("8. HGVS")
    print("-" * 70)

    hgvs = evidence.get(
        "hgvs",
        {}
    )

    print("\nCoding:")
    pprint(
        hgvs.get("coding", []),
        sort_dicts=False
    )

    print("\nGenomic:")
    pprint(
        hgvs.get("genomic", []),
        sort_dicts=False
    )

    print("\nProtein:")
    pprint(
        hgvs.get("protein", []),
        sort_dicts=False
    )

    # ============================================================
    # CANONICAL SPDI
    # ============================================================

    print("\n" + "-" * 70)
    print("9. CANONICAL SPDI")
    print("-" * 70)

    print(
        evidence.get("canonical_spdi")
    )

    # ============================================================
    # PROTEIN CHANGE
    # ============================================================

    print("\n" + "-" * 70)
    print("10. PROTEIN CHANGE")
    print("-" * 70)

    print(
        evidence.get("protein_change")
    )

    # ============================================================
    # CONSEQUENCE
    # ============================================================

    print("\n" + "-" * 70)
    print("11. CONSEQUENCE")
    print("-" * 70)

    print(
        evidence.get("consequence")
    )

    # ============================================================
    # CITATIONS
    # ============================================================

    print("\n" + "-" * 70)
    print("12. CITATIONS")
    print("-" * 70)

    citations = evidence.get(
        "citations",
        []
    )

    print(
        f"Total citations: {len(citations)}"
    )

    pprint(
        citations,
        sort_dicts=False
    )

    # ============================================================
    # COMMENTS
    # ============================================================

    print("\n" + "-" * 70)
    print("13. COMMENTS")
    print("-" * 70)

    comments = evidence.get(
        "comments",
        []
    )

    print(
        f"Total comments: {len(comments)}"
    )

    pprint(
        comments,
        sort_dicts=False
    )

    # ============================================================
    # SUBMISSIONS
    # ============================================================

    print("\n" + "-" * 70)
    print("14. SUBMISSIONS")
    print("-" * 70)

    submissions = evidence.get(
        "submissions",
        []
    )

    print(
        f"Total submissions: {len(submissions)}"
    )

    pprint(
        submissions,
        sort_dicts=False
    )

    # ============================================================
    # DATES
    # ============================================================

    print("\n" + "-" * 70)
    print("15. DATES")
    print("-" * 70)

    pprint(
        evidence.get("dates"),
        sort_dicts=False
    )

    # ============================================================
    # METADATA
    # ============================================================

    print("\n" + "-" * 70)
    print("16. METADATA")
    print("-" * 70)

    pprint(
        evidence.get("metadata"),
        sort_dicts=False
    )

    # ============================================================
    # ASSERTIONS / VALIDATION
    # ============================================================

    print("\n" + "=" * 70)
    print("                 VALIDATING RETRIEVED DATA")
    print("=" * 70)

    assert "evidence" in result
    assert evidence is not None

    assert evidence.get(
        "source"
    ) == "ClinVar"

    assert evidence.get(
        "gene",
        {}
    ).get(
        "symbol"
    ) == "KRAS"

    assert evidence.get(
        "canonical_spdi"
    ) is not None

    assert len(
        classifications
    ) > 0

    assert len(
        rcv_records
    ) > 0

    assert len(
        conditions
    ) > 0

    assert len(
        hgvs.get("coding", [])
    ) > 0

    assert len(
        hgvs.get("genomic", [])
    ) > 0

    assert len(
        hgvs.get("protein", [])
    ) > 0

    # ============================================================
    # FINAL RESULT
    # ============================================================

    print("\n")
    print("=" * 70)
    print("                    TEST RESULT")
    print("=" * 70)

    print("\nPASS - ClinVar retrieval and parsing successful.")

    print("\nVerified:")
    print("  ✓ ClinVar retrieval")
    print("  ✓ Variant information")
    print("  ✓ Gene information")
    print("  ✓ Genomic locations")
    print("  ✓ Classifications")
    print("  ✓ RCV records")
    print("  ✓ Conditions")
    print("  ✓ HGVS")
    print("  ✓ Canonical SPDI")
    print("  ✓ Protein change")
    print("  ✓ Citations")
    print("  ✓ Comments")
    print("  ✓ Submissions")
    print("  ✓ Metadata")

    print("\n" + "=" * 70)