from typing import Any, Dict, Optional

from src.database.repository import (
    StructuredEvidenceRepository,
)

from src.evidence.evidence_unit import (
    create_clinvar_evidence_units,
)

from src.evidence.gnomad_evidence import (
    create_gnomad_evidence_units,
)


def ingest_variant_evidence(
    variant: Dict[str, Any],
    identifiers: Dict[str, Any],
    clinvar_evidence: Optional[
        Dict[str, Any]
    ] = None,
    gnomad_evidence: Optional[
        Dict[str, Any]
    ] = None,
    db_path: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Store a normalized variant and its structured
    evidence in the Structured Evidence Database.
    """

    repository = StructuredEvidenceRepository(
        db_path
    )

    try:

        # ==================================================
        # 1. STORE VARIANT
        # ==================================================

        variant_id = repository.store_variant(
            variant
        )

        # ==================================================
        # 2. STORE IDENTIFIERS
        # ==================================================

        repository.store_identifiers(
            variant_id,
            identifiers,
        )

        # ==================================================
        # 3. CONVERT CLINVAR TO EVIDENCE UNITS
        # ==================================================

        clinvar_units = []

        if (
            clinvar_evidence
            and clinvar_evidence.get("status")
            == "FOUND"
        ):

            clinvar_units = (
                create_clinvar_evidence_units(
                    clinvar_evidence["evidence"]
                )
            )

            repository.store_evidence_units(
                variant_id,
                clinvar_units,
            )

        # ==================================================
        # 4. CONVERT GNOMAD TO EVIDENCE UNITS
        # ==================================================

        gnomad_units = []

        if (
            gnomad_evidence
            and gnomad_evidence.get("status")
            == "FOUND"
        ):

            gnomad_units = (
                create_gnomad_evidence_units(
                    gnomad_evidence
                )
            )

            repository.store_evidence_units(
                variant_id,
                gnomad_units,
            )

        # ==================================================
        # 5. RETURN INGESTION RESULT
        # ==================================================

        return {

            "status": "INGESTED",

            "variant_id": variant_id,

            "variant_key": variant.get(
                "variant_key"
            ),

            "clinvar_evidence_count": len(
                clinvar_units
            ),

            "gnomad_evidence_count": len(
                gnomad_units
            ),

            "total_evidence_count": (
                len(clinvar_units)
                + len(gnomad_units)
            ),
        }

    finally:

        repository.close()