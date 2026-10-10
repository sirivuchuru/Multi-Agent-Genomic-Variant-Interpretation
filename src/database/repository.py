from typing import Any, Dict, List, Optional
from src.database.structured_db import (
    StructuredEvidenceDB,
)



class StructuredEvidenceRepository:
    """
    High-level interface for storing and retrieving
    structured genomic evidence.

    This layer sits between the raw database and
    the Structured RAG retrieval layer.
    """

    def __init__(
        self,
        db_path: Optional[str] = None,
    ):
        self.db = StructuredEvidenceDB(
            db_path
        )

    def close(self) -> None:
        self.db.close()

    # --------------------------------------------------
    # VARIANTS
    # --------------------------------------------------

    def store_variant(
        self,
        variant: Dict[str, Any],
    ) -> int:
        """
        Store a normalized variant.
        """

        variant_id = self.db.insert_variant(
            variant
        )

        return variant_id

    # --------------------------------------------------
    # IDENTIFIERS
    # --------------------------------------------------

    def store_identifiers(
        self,
        variant_id: int,
        identifiers: Dict[str, Any],
    ) -> None:
        """
        Store all known identifiers for a variant.
        """

        simple_identifiers = {
            "rsid": identifiers.get("rsid"),
            "gnomad_variant_id": identifiers.get(
                "gnomad_variant_id"
            ),
            "spdi": identifiers.get("spdi"),
        }

        for identifier_type, value in (
            simple_identifiers.items()
        ):

            if value:
                self.db.insert_identifier(
                    variant_id,
                    identifier_type,
                    value,
                )

        clinvar = identifiers.get(
            "clinvar",
            {}
        )

        for identifier_type in [
            "variation_id",
            "vcv",
        ]:

            value = clinvar.get(
                identifier_type
            )

            if value:

                self.db.insert_identifier(
                    variant_id,
                    f"clinvar_{identifier_type}",
                    value,
                )

        for rcv in clinvar.get(
            "rcvs",
            [],
        ):

            self.db.insert_identifier(
                variant_id,
                "clinvar_rcv",
                rcv,
            )

        hgvs = identifiers.get(
            "hgvs",
            {}
        )

        for hgvs_type in [
            "genomic",
            "coding",
            "protein",
        ]:

            for value in hgvs.get(
                hgvs_type,
                [],
            ):

                self.db.insert_identifier(
                    variant_id,
                    f"hgvs_{hgvs_type}",
                    value,
                )

    # --------------------------------------------------
    # EVIDENCE
    # --------------------------------------------------

    def store_evidence_units(
        self,
        variant_id: int,
        evidence_units: List[Dict[str, Any]],
    ) -> List[int]:
        """
        Store evidence units associated with
        a variant.
        """

        evidence_ids = []

        for evidence in evidence_units:

            evidence_id = (
                self.db.insert_evidence_unit(
                    variant_id,
                    evidence,
                )
            )

            evidence_ids.append(
                evidence_id
            )

        return evidence_ids

    # --------------------------------------------------
    # RETRIEVAL
    # --------------------------------------------------

    def get_variant(
        self,
        variant_key: str,
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve a variant by canonical key.
        """

        return self.db.get_variant_by_key(
            variant_key
        )

    def get_evidence(
        self,
        variant_key: str,
    ) -> List[Dict[str, Any]]:
        """
        Retrieve all structured evidence
        associated with a variant.
        """

        return self.db.get_evidence_for_variant(
            variant_key
        )

    def count_variants(self) -> int:
        return self.db.count_variants()

    def count_evidence(self) -> int:
        return self.db.count_evidence_units()