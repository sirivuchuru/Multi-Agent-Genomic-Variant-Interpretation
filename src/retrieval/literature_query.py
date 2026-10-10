from typing import Any, Dict, List


def build_literature_queries(
    variant: Dict[str, Any],
) -> List[str]:
    """
    Build multiple PubMed queries from a normalized variant.

    The goal is to search using different representations
    of the same biological variant.
    """

    queries = []

    annotation = variant.get(
        "annotation",
        {}
    )

    identifiers = variant.get(
        "identifiers",
        {}
    )

    gene = annotation.get(
        "gene_symbol"
    )

    protein_change = annotation.get(
        "protein_change"
    )

    rsid = identifiers.get(
        "rsid"
    )

    hgvs_protein = identifiers.get(
        "hgvs_protein"
    )

    # ---------------------------------------------------------
    # rsID query
    # ---------------------------------------------------------

    if rsid:
        queries.append(
            f'"{rsid}"'
        )

    # ---------------------------------------------------------
    # Gene + protein query
    # ---------------------------------------------------------

    if gene and protein_change:
        queries.append(
            f'"{gene}" AND "{protein_change}"'
        )

    # ---------------------------------------------------------
    # Gene + rsID query
    # ---------------------------------------------------------

    if gene and rsid:
        queries.append(
            f'"{gene}" AND "{rsid}"'
        )

    # ---------------------------------------------------------
    # Protein HGVS query
    # ---------------------------------------------------------

    if hgvs_protein:
        if isinstance(
            hgvs_protein,
            list,
        ):
            for protein in hgvs_protein:
                queries.append(
                    f'"{protein}"'
                )
        else:
            queries.append(
                f'"{hgvs_protein}"'
            )

    # Remove duplicates
    unique_queries = []

    for query in queries:
        if query not in unique_queries:
            unique_queries.append(query)

    return unique_queries