from typing import Dict, Any


def create_annotation_record(variant: Dict[str, Any]) -> Dict[str, Any]:
    """
    Create the annotation structure for a normalized variant.

    External databases are not queried yet.
    This module defines the interface that future annotation
    and RAG components will use.
    """

    info = variant.get("info", "")

    # Extract gene from INFO field
    gene = None

    if isinstance(info, str):
        for field in info.split(";"):
            if field.startswith("GENE="):
                gene = field.split("=", 1)[1]
                break

    annotation = {
        "variant": {
            "chromosome": variant.get("chromosome"),
            "position": variant.get("position"),
            "id": variant.get("id"),
            "reference": variant.get("reference"),
            "alternate": variant.get("alternate"),
            "variant_type": variant.get("variant_type"),
        },

        "gene": gene,

        "transcript": None,

        "consequence": None,

        "clinical": {
            "clinvar": None,
            "clinical_significance": None,
        },

        "population": {
            "gnomad": None,
            "allele_frequency": None,
        },

        "computational": {
            "cadd": None,
            "alphamissense": None,
            "spliceai": None,
        },

        "literature": [],

        "phenotypes": [],

        "diseases": [],

        "metadata": {
            "annotation_status": "PENDING",
            "sources": []
        }
    }

    return annotation