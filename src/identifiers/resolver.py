from typing import Dict, Any

from src.models.variant_models import (
    NormalizedVariant,
)

from src.identifiers.variant_ids import (
    build_gnomad_variant_id,
    build_variant_key,
    build_spdi,
    build_hgvs_genomic,
)


def resolve_variant_identifiers(
    variant: NormalizedVariant,
) -> Dict[str, Any]:
    """
    Resolve identifiers that can be derived from
    the canonical normalized variant.

    This function does NOT query external databases.

    External identifiers such as ClinVar Variation ID,
    ClinVar VCV, and additional HGVS transcript
    representations will be populated later by
    database/API resolution.
    """

    identifiers = variant.identifiers

    rsid = identifiers.rsid

    clinvar_variation_id = (
        identifiers.clinvar_variation_id
    )

    clinvar_vcv = (
        identifiers.clinvar_vcv
    )

    clinvar_rcvs = list(
        identifiers.clinvar_rcvs
    )

    spdi = identifiers.spdi

    hgvs_genomic = list(
        identifiers.hgvs_genomic
    )

    hgvs_coding = list(
        identifiers.hgvs_coding
    )

    hgvs_protein = list(
        identifiers.hgvs_protein
    )

    derived_gnomad_id = (
        build_gnomad_variant_id(
            variant
        )
    )

    derived_variant_key = (
        build_variant_key(
            variant
        )
    )

    if spdi is None:

        spdi = build_spdi(
            variant
        )

    derived_hgvs = (
        build_hgvs_genomic(
            variant
        )
    )

    if (
        derived_hgvs is not None
        and derived_hgvs not in hgvs_genomic
    ):

        hgvs_genomic.append(
            derived_hgvs
        )

    return {
        "variant_key": derived_variant_key,

        "rsid": rsid,

        "gnomad_variant_id": (
            derived_gnomad_id
        ),

        "clinvar": {
            "variation_id": (
                clinvar_variation_id
            ),
            "vcv": clinvar_vcv,
            "rcvs": clinvar_rcvs,
        },

        "spdi": spdi,

        "hgvs": {
            "genomic": hgvs_genomic,
            "coding": hgvs_coding,
            "protein": hgvs_protein,
        },
    }