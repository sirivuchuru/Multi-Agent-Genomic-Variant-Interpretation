from typing import Any, Dict, List


def create_gnomad_evidence_units(
    evidence: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """
    Convert gnomAD population-frequency information
    into atomic evidence units.

    gnomAD does not provide a pathogenic/benign
    clinical classification here.

    It provides population-frequency evidence that
    can later be used by ACMG reasoning.
    """

    if not evidence:
        return []

    if evidence.get("status") != "FOUND":
        return []

    variant = evidence.get(
        "variant",
        {}
    )

    units = []

    # ==================================================
    # GENOME
    # ==================================================

    genome = evidence.get(
        "genome"
    )

    if genome is not None:

        units.append({

            "evidence_id": (
                "gnomad_genome_"
                f"{variant.get('variant_id', 'unknown')}"
            ),

            "source": "gnomAD",

            "evidence_type": (
                "POPULATION_FREQUENCY"
            ),

            "evidence_text": (
                "Population frequency evidence "
                "from gnomAD genome data."
            ),

            "variant": variant,

            "classification": None,

            "condition": {
                "name": None,
                "id": None,
            },

            "review_status": None,

            "population": {
                "ac": genome.get("ac"),
                "an": genome.get("an"),
                "af": genome.get("af"),
            },

            "source_reliability": None,

            "evidence_strength": None,

            "relevance_score": None,

            "conflict_score": None,
        })

    # ==================================================
    # EXOME
    # ==================================================

    exome = evidence.get(
        "exome"
    )

    if exome is not None:

        units.append({

            "evidence_id": (
                "gnomad_exome_"
                f"{variant.get('variant_id', 'unknown')}"
            ),

            "source": "gnomAD",

            "evidence_type": (
                "POPULATION_FREQUENCY"
            ),

            "evidence_text": (
                "Population frequency evidence "
                "from gnomAD exome data."
            ),

            "variant": variant,

            "classification": None,

            "condition": {
                "name": None,
                "id": None,
            },

            "review_status": None,

            "population": {
                "ac": exome.get("ac"),
                "an": exome.get("an"),
                "af": exome.get("af"),
            },

            "source_reliability": None,

            "evidence_strength": None,

            "relevance_score": None,

            "conflict_score": None,
        })

    return units