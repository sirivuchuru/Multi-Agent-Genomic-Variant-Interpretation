from pathlib import Path

from src.database.structured_db import (
    StructuredEvidenceDB,
)


def test_database_initializes(tmp_path):

    db_path = (
        tmp_path
        / "test_structured_rag.db"
    )

    db = StructuredEvidenceDB(
        db_path
    )

    try:

        assert db.count_variants() == 0

        assert (
            db.count_evidence_units()
            == 0
        )

    finally:

        db.close()