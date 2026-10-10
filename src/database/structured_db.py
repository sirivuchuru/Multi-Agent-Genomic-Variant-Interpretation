import json
import sqlite3

from pathlib import Path

from typing import (
    Any,
    Dict,
    List,
    Optional,
)


DEFAULT_DB_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "structured"
    / "structured_rag.db"
)


class StructuredEvidenceDB:
    """
    SQLite database used as the structured
    evidence store for Structured RAG.
    """

    def __init__(
        self,
        db_path: Optional[str | Path] = None,
    ):

        self.db_path = Path(
            db_path
            if db_path is not None
            else DEFAULT_DB_PATH
        )

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.connection = sqlite3.connect(
            self.db_path
        )

        self.connection.row_factory = (
            sqlite3.Row
        )

        self.initialize()

    # ==================================================
    # DATABASE INITIALIZATION
    # ==================================================

    def initialize(self) -> None:

        from src.database.schema import (
            SCHEMA_SQL,
        )

        self.connection.executescript(
            SCHEMA_SQL
        )

        self.connection.commit()

    # ==================================================
    # CLOSE
    # ==================================================

    def close(self) -> None:

        self.connection.close()

    # ==================================================
    # VARIANT
    # ==================================================

    def insert_variant(
        self,
        variant: Dict[str, Any],
    ) -> int:
        """
        Insert a normalized variant.

        Existing variants are not duplicated because
        variant_key is unique.
        """

        coordinates = variant[
            "coordinates"
        ]

        annotation = variant.get(
            "annotation",
            {},
        )

        variant_key = (
            f"{coordinates['genome_build']}:"
            f"{coordinates['chromosome']}:"
            f"{coordinates['position']}:"
            f"{coordinates['reference']}:"
            f"{coordinates['alternate']}"
        )

        self.connection.execute(
            """
            INSERT OR IGNORE INTO variants (

                variant_key,

                chromosome,
                position,

                reference,
                alternate,

                genome_build,

                gene_symbol,
                gene_id,

                consequence,
                protein_change,
                variant_type,

                source,

                validation_status,
                normalization_status
            )

            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?
            )
            """,
            (
                variant_key,

                coordinates[
                    "chromosome"
                ],

                coordinates[
                    "position"
                ],

                coordinates[
                    "reference"
                ],

                coordinates[
                    "alternate"
                ],

                coordinates[
                    "genome_build"
                ],

                annotation.get(
                    "gene_symbol"
                ),

                annotation.get(
                    "gene_id"
                ),

                annotation.get(
                    "consequence"
                ),

                annotation.get(
                    "protein_change"
                ),

                annotation.get(
                    "variant_type"
                ),

                variant.get(
                    "source"
                ),

                variant.get(
                    "validation_status"
                ),

                variant.get(
                    "normalization_status"
                ),
            ),
        )

        self.connection.commit()

        row = self.connection.execute(
            """
            SELECT id
            FROM variants
            WHERE variant_key = ?
            """,
            (
                variant_key,
            ),
        ).fetchone()

        if row is None:

            raise RuntimeError(
                "Variant could not be inserted"
            )

        return int(
            row["id"]
        )

    # ==================================================
    # IDENTIFIERS
    # ==================================================

    def insert_identifier(
        self,
        variant_id: int,
        identifier_type: str,
        identifier_value: str,
    ) -> None:

        if not identifier_value:
            return

        self.connection.execute(
            """
            INSERT OR IGNORE INTO
            variant_identifiers (

                variant_id,

                identifier_type,
                identifier_value
            )

            VALUES (?, ?, ?)
            """,
            (
                variant_id,
                identifier_type,
                identifier_value,
            ),
        )

        self.connection.commit()

    # ==================================================
    # EVIDENCE
    # ==================================================

    def insert_evidence_unit(
        self,
        variant_id: int,
        evidence: Dict[str, Any],
    ) -> int:
        """
        Store one atomic evidence unit.
        """

        cursor = self.connection.execute(
            """
            INSERT OR IGNORE INTO
            evidence_units (

                evidence_id,

                variant_id,

                source,

                evidence_type,

                classification,

                condition_name,
                condition_id,

                review_status,

                evidence_text,

                evidence_strength,
                relevance_score,
                conflict_score,
                source_reliability
            )

            VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?
            )
            """,
            (
                evidence.get(
                    "evidence_id"
                ),

                variant_id,

                evidence.get(
                    "source",
                    "UNKNOWN",
                ),

                evidence.get(
                    "evidence_type",
                    "UNKNOWN",
                ),

                evidence.get(
                    "classification"
                ),

                evidence.get(
                    "condition",
                    {},
                ).get(
                    "name"
                ),

                evidence.get(
                    "condition",
                    {},
                ).get(
                    "id"
                ),

                evidence.get(
                    "review_status"
                ),

                evidence.get(
                    "evidence_text"
                ),

                evidence.get(
                    "evidence_strength"
                ),

                evidence.get(
                    "relevance_score"
                ),

                evidence.get(
                    "conflict_score"
                ),

                evidence.get(
                    "source_reliability"
                ),
            ),
        )

        self.connection.commit()

        row = self.connection.execute(
            """
            SELECT id
            FROM evidence_units
            WHERE evidence_id = ?
            """,
            (
                evidence.get(
                    "evidence_id"
                ),
            ),
        ).fetchone()

        if row is None:

            raise RuntimeError(
                "Evidence unit could not be inserted"
            )

        return int(
            row["id"]
        )

    # ==================================================
    # PROVENANCE
    # ==================================================

    def insert_provenance(
        self,
        evidence_unit_id: int,
        source_name: str,
        source_record_id: Optional[str] = None,
        source_url: Optional[str] = None,
        retrieved_at: Optional[str] = None,
        metadata: Optional[
            Dict[str, Any]
        ] = None,
    ) -> None:

        metadata_json = None

        if metadata is not None:

            metadata_json = json.dumps(
                metadata
            )

        self.connection.execute(
            """
            INSERT INTO
            evidence_provenance (

                evidence_unit_id,

                source_name,

                source_record_id,

                source_url,

                retrieved_at,

                metadata
            )

            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                evidence_unit_id,

                source_name,

                source_record_id,

                source_url,

                retrieved_at,

                metadata_json,
            ),
        )

        self.connection.commit()

    # ==================================================
    # RETRIEVE VARIANT
    # ==================================================

    def get_variant_by_key(
        self,
        variant_key: str,
    ) -> Optional[
        Dict[str, Any]
    ]:

        row = self.connection.execute(
            """
            SELECT *
            FROM variants
            WHERE variant_key = ?
            """,
            (
                variant_key,
            ),
        ).fetchone()

        if row is None:
            return None

        return dict(row)

    # ==================================================
    # RETRIEVE EVIDENCE
    # ==================================================

    def get_evidence_for_variant(
        self,
        variant_key: str,
    ) -> List[
        Dict[str, Any]
    ]:

        rows = self.connection.execute(
            """
            SELECT

                e.*,

                v.variant_key,

                v.gene_symbol,

                v.genome_build,

                v.chromosome,

                v.position,

                v.reference,

                v.alternate

            FROM evidence_units e

            JOIN variants v
                ON e.variant_id = v.id

            WHERE v.variant_key = ?

            ORDER BY e.id
            """,
            (
                variant_key,
            ),
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    # ==================================================
    # COUNTS
    # ==================================================

    def count_variants(self) -> int:

        row = self.connection.execute(
            """
            SELECT COUNT(*) AS count
            FROM variants
            """
        ).fetchone()

        return int(
            row["count"]
        )

    def count_evidence_units(self) -> int:

        row = self.connection.execute(
            """
            SELECT COUNT(*) AS count
            FROM evidence_units
            """
        ).fetchone()

        return int(
            row["count"]
        )