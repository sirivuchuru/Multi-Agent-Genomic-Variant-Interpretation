from pathlib import Path

from src.database.repository import (
    StructuredEvidenceRepository,
)

from src.retrieval.structured_rag import (
    build_structured_evidence_context,
)


def test_structured_database_initialization(
    tmp_path,
):

    db_path = (
        tmp_path
        / "structured_rag.db"
    )

    repository = (
        StructuredEvidenceRepository(
            str(db_path)
        )
    )

    try:

        assert (
            repository.count_variants()
            == 0
        )

        assert (
            repository.count_evidence()
            == 0
        )

    finally:

        repository.close()


def test_structured_rag_not_found(
    tmp_path,
):

    db_path = (
        tmp_path
        / "structured_rag.db"
    )

    result = (
        build_structured_evidence_context(
            "GRCh38:12:999999999:C:G",
            str(db_path),
        )
    )

    assert (
        result["status"]
        == "NOT_FOUND"
    )

    assert (
        result["evidence_count"]
        == 0
    )


def test_structured_rag_retrieves_stored_variant(
    tmp_path,
):

    db_path = (
        tmp_path
        / "structured_rag.db"
    )

    repository = (
        StructuredEvidenceRepository(
            str(db_path)
        )
    )

    try:

        variant = {

            "coordinates": {

                "chromosome": "12",

                "position": 25245350,

                "reference": "C",

                "alternate": "G",

                "genome_build": "GRCh38",
            },

            "annotation": {

                "gene_symbol": "KRAS",

                "gene_id": "3845",

                "consequence": (
                    "missense_variant"
                ),

                "protein_change": "G12A",

                "variant_type": "SNV",
            },

            "source": "VCF",

            "validation_status": "VALID",

            "normalization_status": (
                "NORMALIZED"
            ),
        }

        variant_id = (
            repository.store_variant(
                variant
            )
        )

        evidence = {

            "evidence_id": (
                "test_clinvar_001"
            ),

            "source": "ClinVar",

            "evidence_type": (
                "CLINICAL_CLASSIFICATION"
            ),

            "classification": (
                "Pathogenic"
            ),

            "condition": {

                "name": (
                    "Test condition"
                ),

                "id": "TEST001",
            },

            "review_status": (
                "criteria provided"
            ),

            "evidence_text": (
                "Test ClinVar evidence."
            ),
        }

        repository.store_evidence_units(
            variant_id,
            [evidence],
        )

    finally:

        repository.close()

    result = (
        build_structured_evidence_context(
            "GRCh38:12:25245350:C:G",
            str(db_path),
        )
    )

    assert (
        result["status"]
        == "FOUND"
    )

    assert (
        result["variant"]["gene_symbol"]
        == "KRAS"
    )

    assert (
        result["evidence_count"]
        == 1
    )

    assert (
        result["sources"]
        == ["ClinVar"]
    )

    assert (
        result["evidence"][0][
            "classification"
        ]
        == "Pathogenic"
    )