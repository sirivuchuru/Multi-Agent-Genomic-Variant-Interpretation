import requests


GNOMAD_API_URL = "https://gnomad.broadinstitute.org/api"


def test_gnomad_variant_query():

    query = """
    query TestVariant(
        $variantId: String!,
        $dataset: DatasetId!
    ) {
        variant(
            variantId: $variantId,
            dataset: $dataset
        ) {
            variant_id
            rsids
            reference_genome
            chrom
            pos
            ref
            alt

            genome {
                ac
                an
                af

                populations {
                    id
                    ac
                    an
                }
            }

            exome {
                ac
                an
                af

                populations {
                    id
                    ac
                    an
                }
            }
        }
    }
    """

    variables = {
        "variantId": "12-25245350-C-G",
        "dataset": "gnomad_r4"
    }

    response = requests.post(
        GNOMAD_API_URL,
        json={
            "query": query,
            "variables": variables
        },
        headers={
            "Content-Type": "application/json"
        },
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    print("\n==============================")
    print("gnomAD API RESPONSE")
    print("==============================")

    print(data)

    assert "errors" not in data

    assert "data" in data

    variant = (
        data["data"]
        .get("variant")
    )

    assert variant is not None

    assert variant["variant_id"] is not None

    assert variant["chrom"] == "12"

    assert variant["pos"] == 25245350

    assert variant["ref"] == "C"

    assert variant["alt"] == "G"
from src.retrieval.structured_rag import (
    retrieve_gnomad_evidence
)


def test_gnomad_retrieval():

    result = retrieve_gnomad_evidence(
        "12-25245350-C-G"
    )

    assert result["status"] == "FOUND"

    assert result["source"] == "gnomAD"

    variant = result["variant"]

    assert variant["variant_id"] == (
        "12-25245350-C-G"
    )

    assert variant["reference_genome"] == (
        "GRCh38"
    )

    assert variant["chromosome"] == "12"

    assert variant["position"] == 25245350

    assert variant["reference"] == "C"

    assert variant["alternate"] == "G"

    assert "exome" in result

    assert result["exome"] is not None