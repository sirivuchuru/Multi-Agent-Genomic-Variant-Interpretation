from typing import Dict, Any, List


def create_clinvar_evidence_units(
    evidence: Dict[str, Any]
) -> List[Dict[str, Any]]:
    """
    Convert parsed ClinVar evidence into atomic evidence units.

    Each RCV-condition-classification relationship becomes
    an individual evidence unit.

    The function does not assign evidence strength or
    reliability scores yet. Those will be handled later
    by the evidence-fusion / EWCC layer.
    """

    evidence_units = []

    variant = evidence.get(
        "variant",
        {}
    )

    gene = evidence.get(
        "gene",
        {}
    )

    rcv_records = evidence.get(
        "rcv_records",
        []
    )

    submissions = evidence.get(
        "submissions",
        []
    )

    citations = evidence.get(
        "citations",
        []
    )

    comments = evidence.get(
        "comments",
        []
    )

    # ========================================================
    # CREATE ONE EVIDENCE UNIT PER RCV
    # ========================================================

    for index, rcv in enumerate(
        rcv_records,
        start=1
    ):

        conditions = rcv.get(
            "conditions",
            []
        )

        # ----------------------------------------------------
        # If an RCV has no condition, preserve the RCV as an
        # evidence unit instead of silently discarding it.
        # ----------------------------------------------------

        if not conditions:

            conditions = [
                {
                    "name": None,
                    "id": None,
                    "database": None
                }
            ]

        for condition in conditions:

            evidence_id = (
                f"clinvar_"
                f"{rcv.get('accession', 'unknown')}_"
                f"{index}"
            )

            unit = {

                "evidence_id": evidence_id,

                "source": "ClinVar",
                "evidence_type": "CLINICAL_CLASSIFICATION",

                "evidence_text": (
                    f"ClinVar classification: "
                    f"{rcv.get('classification')}"
                ),

                # ------------------------------------------------
                # Variant
                # ------------------------------------------------

                "variant": {
                    "variation_id": variant.get(
                        "variation_id"
                    ),
                    "vcv_accession": variant.get(
                        "vcv_accession"
                    ),
                    "variation_name": variant.get(
                        "variation_name"
                    ),
                },

                # ------------------------------------------------
                # Gene
                # ------------------------------------------------

                "gene": {
                    "symbol": gene.get(
                        "symbol"
                    ),
                    "gene_id": gene.get(
                        "gene_id"
                    ),
                },

                # ------------------------------------------------
                # RCV
                # ------------------------------------------------

                "rcv": {
                    "accession": rcv.get(
                        "accession"
                    ),
                    "version": rcv.get(
                        "version"
                    ),
                    "title": rcv.get(
                        "title"
                    ),
                },

                # ------------------------------------------------
                # Condition
                # ------------------------------------------------

                "condition": {
                    "name": condition.get(
                        "name"
                    ),
                    "id": condition.get(
                        "id"
                    ),
                    "database": condition.get(
                        "database"
                    ),
                },

                # ------------------------------------------------
                # Interpretation
                # ------------------------------------------------

                "classification": rcv.get(
                    "classification"
                ),

                "review_status": rcv.get(
                    "review_status"
                ),

                "date_last_evaluated": rcv.get(
                    "date_last_evaluated"
                ),

                "submission_count": rcv.get(
                    "submission_count"
                ),

                # ------------------------------------------------
                # Supporting information
                # ------------------------------------------------

                "supporting_comments": comments,

                "citations": citations,

                "submissions": submissions,

                # ------------------------------------------------
                # Future EWCC fields
                # ------------------------------------------------
                #
                # These are intentionally not calculated yet.
                # The EWCC algorithm will determine them later.
                #

                "source_reliability": None,

                "evidence_strength": None,

                "relevance_score": None,

                "conflict_score": None,
            }

            evidence_units.append(
                unit
            )

    return evidence_units