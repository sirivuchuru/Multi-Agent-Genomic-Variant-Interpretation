import requests
import xml.etree.ElementTree as ET
from typing import Dict, Any
from src.database.repository import (
    StructuredEvidenceRepository,
)
# ============================================================
# NCBI / CLINVAR CONFIGURATION
# ============================================================
NCBI_BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
# ============================================================
# HELPER FUNCTIONS
# ============================================================
def build_structured_evidence_context(
    variant_key: str,
    db_path: str | None = None,
) -> Dict[str, Any]:
    """
    Retrieve structured evidence from the local
    Structured Evidence Database.

    This is the Structured RAG retrieval layer.

    It retrieves evidence that can later be supplied
    to the Classification Agent and Critic Agent.
    """

    repository = StructuredEvidenceRepository(
        db_path
    )

    try:

        # ==================================================
        # RETRIEVE VARIANT
        # ==================================================

        variant = repository.get_variant(
            variant_key
        )

        if variant is None:

            return {
                "status": "NOT_FOUND",

                "variant_key": variant_key,

                "variant": None,

                "evidence": [],

                "evidence_count": 0,

                "sources": [],
            }

        # ==================================================
        # RETRIEVE EVIDENCE
        # ==================================================

        evidence = repository.get_evidence(
            variant_key
        )

        # ==================================================
        # GROUP SOURCES
        # ==================================================

        sources = sorted({
            item.get("source")
            for item in evidence
            if item.get("source")
        })

        # ==================================================
        # GROUP EVIDENCE TYPES
        # ==================================================

        evidence_types = sorted({
            item.get("evidence_type")
            for item in evidence
            if item.get("evidence_type")
        })

        # ==================================================
        # RETURN EVIDENCE-GROUNDED CONTEXT
        # ==================================================

        return {

            "status": "FOUND",

            "variant_key": variant_key,

            "variant": variant,

            "evidence": evidence,

            "evidence_count": len(
                evidence
            ),

            "sources": sources,

            "evidence_types": (
                evidence_types
            ),
        }

    finally:

        repository.close()
def _get_text(
    element: ET.Element,
    path: str
) -> str | None:
    """
    Safely get text from an XML element.
    """

    child = element.find(path)

    if child is not None and child.text:
        return child.text.strip()

    return None
# ============================================================
# 1. SEARCH CLINVAR
# ============================================================
def search_clinvar(variant_id: str) -> Dict[str, Any]:
    """
    Search ClinVar using a variant identifier such as rsID.
    """

    search_url = f"{NCBI_BASE_URL}/esearch.fcgi"

    search_params = {
        "db": "clinvar",
        "term": variant_id,
        "retmode": "json"
    }

    response = requests.get(
        search_url,
        params=search_params,
        timeout=10
    )

    response.raise_for_status()

    search_data = response.json()

    id_list = (
        search_data
        .get("esearchresult", {})
        .get("idlist", [])
    )

    if not id_list:
        return {
            "found": False,
            "clinvar_id": None
        }

    return {
        "found": True,
        "clinvar_id": id_list[0]
    }
# ============================================================
# 2. GET CLINVAR SUMMARY
# ============================================================
def get_clinvar_summary(
    clinvar_id: str
) -> Dict[str, Any]:
    """
    Retrieve ClinVar summary information.
    """

    summary_url = f"{NCBI_BASE_URL}/esummary.fcgi"

    summary_params = {
        "db": "clinvar",
        "id": clinvar_id,
        "retmode": "json"
    }

    response = requests.get(
        summary_url,
        params=summary_params,
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    result = data.get("result", {})

    record = result.get(str(clinvar_id), {})

    return record
# ============================================================
# 3. GET CLINVAR XML
# ============================================================
def get_clinvar_xml(
    variant_id: str
) -> str:
    """
    Retrieve the raw ClinVar VCV XML.

    The variant_id can be an rsID such as rs121913529.
    """
    # --------------------------------------------------------
    # Step 1: Search ClinVar
    # --------------------------------------------------------
    search_result = search_clinvar(
        variant_id
    )

    if not search_result["found"]:
        return ""

    clinvar_id = search_result["clinvar_id"]

    # --------------------------------------------------------
    # Step 2: Get summary
    # --------------------------------------------------------

    summary = get_clinvar_summary(
        clinvar_id
    )

    # --------------------------------------------------------
    # Step 3: Obtain VCV accession
    # --------------------------------------------------------

    accession = (
        summary.get("accession")
        or summary.get("accessionversion")
    )

    if not accession:
        return ""

    # --------------------------------------------------------
    # Step 4: Fetch VCV XML
    # --------------------------------------------------------

    fetch_url = f"{NCBI_BASE_URL}/efetch.fcgi"

    fetch_params = {
        "db": "clinvar",
        "rettype": "vcv",
        "id": accession,
        "retmode": "xml"
    }

    response = requests.get(
        fetch_url,
        params=fetch_params,
        timeout=10
    )

    response.raise_for_status()

    return response.text

# ============================================================
# 4. PARSE CLINVAR XML
# ============================================================
def parse_clinvar_xml(
    xml_text: str
) -> Dict[str, Any]:
    """
    Parse a ClinVar VCV XML record into a structured
    evidence representation.
    """

    if not xml_text:
        return {}

    root = ET.fromstring(
        xml_text
    )
    # ========================================================
    # FIND VARIATION ARCHIVE
    # ========================================================

    variation = root.find(
        ".//VariationArchive"
    )

    if variation is None:
        return {}

    # ========================================================
    # 5. BASIC VARIANT INFORMATION
    # ========================================================

    variant_data = {
        "variation_id": variation.get(
            "VariationID"
        ),
        "vcv_accession": variation.get(
            "Accession"
        ),
        "version": variation.get(
            "Version"
        ),
        "variation_name": variation.get(
            "VariationName"
        ),
        "variant_type": variation.get(
            "VariationType"
        ),
        "record_status": _get_text(
            variation,
            "./RecordStatus"
        ),
    }

    # ========================================================
    # 6. GENE INFORMATION
    # ========================================================

    gene_element = variation.find(
        ".//GeneList/Gene"
    )

    gene_data = {
        "symbol": None,
        "gene_id": None,
        "hgnc_id": None,
        "full_name": None,
    }

    if gene_element is not None:

        gene_data["symbol"] = gene_element.get(
            "Symbol"
        )

        gene_data["gene_id"] = gene_element.get(
            "GeneID"
        )

        gene_data["hgnc_id"] = gene_element.get(
            "HGNC_ID"
        )

        gene_data["full_name"] = gene_element.get(
            "FullName"
        )

    # ========================================================
    # 7. LOCATIONS
    # ========================================================

    locations = []

    for location in variation.findall(
        ".//SequenceLocation"
    ):

        assembly = location.get(
            "Assembly"
        )

        # Only include actual variant locations
        # that have positionVCF.
        if location.get("positionVCF"):

            position = location.get(
                "positionVCF"
            )

            try:
                position = int(position)
            except (TypeError, ValueError):
                pass

            locations.append({
                "assembly": assembly,
                "chromosome": location.get(
                    "Chr"
                ),
                "position": position,
                "reference": location.get(
                    "referenceAlleleVCF"
                ),
                "alternate": location.get(
                    "alternateAlleleVCF"
                ),
                "accession": location.get(
                    "Accession"
                ),
            })

    # Remove duplicate locations
    unique_locations = []

    seen_locations = set()

    for location in locations:

        key = (
            location.get("assembly"),
            location.get("chromosome"),
            location.get("position"),
            location.get("reference"),
            location.get("alternate"),
        )

        if key not in seen_locations:

            seen_locations.add(key)

            unique_locations.append(
                location
            )

    locations = unique_locations

    # ========================================================
    # 8. CLINICAL CLASSIFICATIONS
    # ========================================================

    classifications = []

    # --------------------------------------------------------
    # IMPORTANT:
    # We specifically retrieve the aggregate Classifications
    # section instead of searching every GermlineClassification
    # in the entire XML.
    # --------------------------------------------------------

    aggregate = variation.find(
        ".//Classifications"
    )

    if aggregate is not None:

        germline = aggregate.find(
            "./GermlineClassification"
        )

        classification_data = {
            "type": "germline",
            "classification": None,
            "review_status": None,
            "date_last_evaluated": None,
            "number_of_submissions": None,
            "number_of_submitters": None,
            "explanation": None,
            "history": [],
        }

        if germline is not None:

            # ------------------------------------------------
            # Date
            # ------------------------------------------------

            classification_data[
                "date_last_evaluated"
            ] = germline.get(
                "DateLastEvaluated"
            )

            # ------------------------------------------------
            # Submission counts
            # ------------------------------------------------

            classification_data[
                "number_of_submissions"
            ] = germline.get(
                "NumberOfSubmissions"
            )

            classification_data[
                "number_of_submitters"
            ] = germline.get(
                "NumberOfSubmitters"
            )

            # ------------------------------------------------
            # Review status
            # ------------------------------------------------

            review = germline.find(
                "./ReviewStatus"
            )

            if (
                review is not None
                and review.text
            ):

                classification_data[
                    "review_status"
                ] = review.text.strip()

            # ------------------------------------------------
            # Main classification
            # ------------------------------------------------

            description = germline.find(
                "./Description"
            )

            if (
                description is not None
                and description.text
            ):

                classification_data[
                    "classification"
                ] = description.text.strip()

            # ------------------------------------------------
            # Explanation
            # ------------------------------------------------

            explanation = germline.find(
                "./Explanation"
            )

            if (
                explanation is not None
                and explanation.text
            ):

                classification_data[
                    "explanation"
                ] = explanation.text.strip()

            # ------------------------------------------------
            # Historical classifications
            # ------------------------------------------------

            for history in germline.findall(
                "./DescriptionHistory"
            ):

                history_description = (
                    history.find(
                        "./Description"
                    )
                )

                if (
                    history_description is not None
                    and history_description.text
                ):

                    classification_data[
                        "history"
                    ].append({
                        "date": history.get(
                            "Dated"
                        ),
                        "classification": (
                            history_description
                            .text
                            .strip()
                        ),
                    })

        classifications.append(
            classification_data
        )
            # ========================================================
        # 8B. RCV RECORDS
        # ========================================================
        #
        # RCV = Reference ClinVar Variation
        #
        # An RCV connects:
        #
        # Variant
        #    ↓
        # RCV record
        #    ↓
        # Condition
        #    ↓
        # Classification
        #
        # This relationship is important for evidence-level
        # reasoning because the same variant can have different
        # interpretations for different conditions.
        # ========================================================

        rcv_records = []

        for rcv in variation.findall(
            ".//RCVAccession"
        ):

            rcv_data = {
                "accession": rcv.get(
                    "Accession"
                ),
                "version": rcv.get(
                    "Version"
                ),
                "title": rcv.get(
                    "Title"
                ),
                "conditions": [],
                "classification": None,
                "review_status": None,
                "date_last_evaluated": None,
                "submission_count": None,
            }

            # ----------------------------------------------------
            # RCV CONDITIONS
            # ----------------------------------------------------

            for condition in rcv.findall(
                ".//ClassifiedCondition"
            ):

                condition_data = {
                    "name": (
                        condition.text.strip()
                        if condition.text
                        else None
                    ),
                    "id": condition.get(
                        "ID"
                    ),
                    "database": condition.get(
                        "DB"
                    ),
                }

                if condition_data not in rcv_data[
                    "conditions"
                ]:

                    rcv_data[
                        "conditions"
                    ].append(
                        condition_data
                    )

            # ----------------------------------------------------
            # RCV CLASSIFICATION
            # ----------------------------------------------------

            germline = rcv.find(
                ".//RCVClassifications/GermlineClassification"
            )

            if germline is not None:

                rcv_data[
                    "date_last_evaluated"
                ] = germline.get(
                    "DateLastEvaluated"
                )

                rcv_data[
                    "submission_count"
                ] = germline.get(
                    "SubmissionCount"
                )

                # ----------------------------------------------
                # Review status
                # ----------------------------------------------

                review = germline.find(
                    "./ReviewStatus"
                )

                if (
                    review is not None
                    and review.text
                ):

                    rcv_data[
                        "review_status"
                    ] = review.text.strip()

                # ----------------------------------------------
                # Classification
                # ----------------------------------------------

                description = germline.find(
                    "./Description"
                )

                if (
                    description is not None
                    and description.text
                ):

                    rcv_data[
                        "classification"
                    ] = description.text.strip()

            rcv_records.append(
                rcv_data
            )

        # --------------------------------------------------------
        # Remove duplicate RCV records
        # --------------------------------------------------------

        unique_rcv_records = []

        seen_rcv = set()

        for rcv in rcv_records:

            key = (
                rcv.get("accession"),
                rcv.get("version"),
            )

            if key not in seen_rcv:

                seen_rcv.add(key)

                unique_rcv_records.append(
                    rcv
                )

        rcv_records = unique_rcv_records
    # ========================================================
    # 9. CONDITIONS
    # ========================================================

    conditions = []

    for condition in variation.findall(
        ".//ClassifiedCondition"
    ):

        name = (
            condition.text.strip()
            if condition.text
            else None
        )

        condition_data = {
            "name": name,
            "id": condition.get(
                "ID"
            ),
            "database": condition.get(
                "DB"
            ),
        }

        conditions.append(
            condition_data
        )

    # --------------------------------------------------------
    # Remove duplicate conditions
    # --------------------------------------------------------

    unique_conditions = []

    seen_conditions = set()

    for condition in conditions:

        key = (
            condition.get("id"),
            condition.get("name")
        )

        if key not in seen_conditions:

            seen_conditions.add(key)

            unique_conditions.append(
                condition
            )

    conditions = unique_conditions

    # ========================================================
    # 10. HGVS INFORMATION
    # ========================================================

    hgvs = {
        "protein": [],
        "genomic": [],
        "coding": [],
    }

    for hgvs_element in variation.findall(
        ".//HGVS"
    ):

        hgvs_type = hgvs_element.get(
            "Type"
        )

        # ----------------------------------------------------
        # Protein expressions
        # ----------------------------------------------------

        for protein in hgvs_element.findall(
            "./ProteinExpression"
        ):

            expression = protein.find(
                "./Expression"
            )

            if (
                expression is not None
                and expression.text
            ):

                value = expression.text.strip()

                if value not in hgvs[
                    "protein"
                ]:

                    hgvs[
                        "protein"
                    ].append(value)

        # ----------------------------------------------------
        # Nucleotide expressions
        # ----------------------------------------------------

        for nucleotide in hgvs_element.findall(
            "./NucleotideExpression"
        ):

            expression = nucleotide.find(
                "./Expression"
            )

            if (
                expression is not None
                and expression.text
            ):

                value = expression.text.strip()

                if hgvs_type == "coding":

                    if value not in hgvs[
                        "coding"
                    ]:

                        hgvs[
                            "coding"
                        ].append(value)

                else:

                    if value not in hgvs[
                        "genomic"
                    ]:

                        hgvs[
                            "genomic"
                        ].append(value)

    # ========================================================
    # CANONICAL SPDI
    # ========================================================

    canonical_spdi = _get_text(
        variation,
        ".//CanonicalSPDI"
    )

    # ========================================================
    # PROTEIN CHANGE
    # ========================================================

    protein_change = _get_text(
        variation,
        ".//ProteinChange"
    )

    # ========================================================
    # CONSEQUENCE
    # ========================================================

    consequence = {
        "type": None,
        "so_id": None,
    }

    molecular_consequence = variation.find(
        ".//MolecularConsequence"
    )

    if molecular_consequence is not None:

        consequence["type"] = (
            molecular_consequence.get(
                "Type"
            )
        )

        consequence["so_id"] = (
            molecular_consequence.get(
                "ID"
            )
        )

    # ========================================================
    # 11. CITATIONS
    # ========================================================

    citations = []

    for citation in variation.findall(
        ".//Citation"
    ):

        citation_type = citation.get(
            "Type"
        )

        abbreviation = citation.get(
            "Abbrev"
        )

        ids = []

        for id_element in citation.findall(
            "./ID"
        ):

            if id_element.text:

                ids.append({
                    "source": id_element.get(
                        "Source"
                    ),
                    "id": id_element.text.strip(),
                })

        citation_text = _get_text(
            citation,
            "./CitationText"
        )

        url = _get_text(
            citation,
            "./URL"
        )

        citations.append({
            "type": citation_type,
            "abbreviation": abbreviation,
            "ids": ids,
            "text": citation_text,
            "url": url,
        })

    # ========================================================
    # 12. SUBMISSIONS
    # ========================================================

    submissions = []

    for assertion in variation.findall(
        ".//ClinicalAssertion"
    ):

        accession = assertion.find(
            "./ClinVarAccession"
        )

        submission_id = assertion.find(
            "./ClinVarSubmissionID"
        )

        classification = assertion.find(
            "./Classification"
        )

        submission = {
            "submitter": None,
            "submitter_id": None,
            "scv_accession": None,
            "version": None,
            "organization_category": None,
            "organization_id": None,
            "organization_abbreviation": None,
            "submission_date": assertion.get(
                "SubmissionDate"
            ),
            "date_last_updated": assertion.get(
                "DateLastUpdated"
            ),
            "record_status": _get_text(
                assertion,
                "./RecordStatus"
            ),
            "classification": None,
            "review_status": None,
        }

        # ----------------------------------------------------
        # ClinVar accession / submitter
        # ----------------------------------------------------

        if accession is not None:

            submission[
                "submitter"
            ] = accession.get(
                "SubmitterName"
            )

            submission[
                "scv_accession"
            ] = accession.get(
                "Accession"
            )

            submission[
                "version"
            ] = accession.get(
                "Version"
            )

            submission[
                "organization_category"
            ] = accession.get(
                "OrganizationCategory"
            )

            submission[
                "organization_id"
            ] = accession.get(
                "OrgID"
            )

            submission[
                "organization_abbreviation"
            ] = accession.get(
                "OrgAbbreviation"
            )

        # ----------------------------------------------------
        # Local submission key
        # ----------------------------------------------------

        if submission_id is not None:

            submission[
                "submitter_id"
            ] = submission_id.get(
                "localKey"
            )

        # ----------------------------------------------------
        # Classification
        # ----------------------------------------------------

        if classification is not None:

            review = classification.find(
                "./ReviewStatus"
            )

            if (
                review is not None
                and review.text
            ):

                submission[
                    "review_status"
                ] = review.text.strip()

            germline = classification.find(
                "./GermlineClassification"
            )

            if (
                germline is not None
                and germline.text
            ):

                submission[
                    "classification"
                ] = germline.text.strip()

        submissions.append(
            submission
        )

    # ========================================================
    # 13. COMMENTS
    # ========================================================

    comments = []

    for comment in variation.findall(
        ".//Comment"
    ):

        if comment.text:

            text = comment.text.strip()

            if text:

                comments.append(
                    text
                )

    # Remove duplicate comments

    comments = list(
        dict.fromkeys(
            comments
        )
    )

    # ========================================================
    # 14. EXPLANATIONS
    # ========================================================

    explanations = []

    for explanation in variation.findall(
        ".//Explanation"
    ):

        if explanation.text:

            text = explanation.text.strip()

            if text and text not in explanations:

                explanations.append(
                    text
                )

    # ========================================================
    # 15. DATES
    # ========================================================

    dates = {
        "first_submitted": variation.get(
            "DateCreated"
        ),
        "last_updated": variation.get(
            "DateLastUpdated"
        ),
        "most_recent_submission": variation.get(
            "MostRecentSubmission"
        ),
    }

    # ========================================================
    # 16. METADATA
    # ========================================================

    metadata = {
        "annotation_status": "COMPLETE",
        "sources": [
            "ClinVar"
        ],
        "record_type": variation.get(
            "RecordType"
        ),
        "number_of_submissions": variation.get(
            "NumberOfSubmissions"
        ),
        "number_of_submitters": variation.get(
            "NumberOfSubmitters"
        ),
    }

    # ========================================================
    # 17. FINAL EVIDENCE OBJECT
    # ========================================================

    evidence = {

        "source": "ClinVar",

        "variant": variant_data,

        "gene": gene_data,

        "locations": locations,

        "canonical_spdi": canonical_spdi,

        "protein_change": protein_change,

        "hgvs": hgvs,

        "consequence": consequence,

        "classifications": classifications,

        "rcv_records": rcv_records,

        "conditions": conditions,

        "submissions": submissions,

        "citations": citations,

        "comments": comments,

        "explanations": explanations,

        "dates": dates,

        "metadata": metadata,
    }

    return evidence


# ============================================================
# 18. MAIN CLINVAR RETRIEVAL FUNCTION
# ============================================================

def retrieve_clinvar_evidence(
    variant_id: str
) -> Dict[str, Any]:
    """
    Complete ClinVar retrieval pipeline.

    Search -> Summary -> VCV XML -> Parse -> Evidence
    """

    xml = get_clinvar_xml(
        variant_id
    )

    if not xml:

        return {
            "source": "ClinVar",
            "status": "NOT_FOUND",
            "variant_id": variant_id,
            "evidence": None,
        }

    evidence = parse_clinvar_xml(
        xml
    )

    return {
        "source": "ClinVar",
        "status": "FOUND",
        "variant_id": variant_id,
        "evidence": evidence,
    }
# ========================================================
# GNOMAD
# ========================================================

GNOMAD_API_URL = (
    "https://gnomad.broadinstitute.org/api"
)


def get_gnomad_variant(
    variant_id: str
) -> Dict[str, Any]:

    query = """
    query GetVariant(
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
        "variantId": variant_id,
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

    if "errors" in data:

        return {
            "status": "ERROR",
            "source": "gnomAD",
            "variant_id": variant_id,
            "errors": data["errors"]
        }

    variant = (
        data.get("data", {}).get("variant")
    )

    if variant is None:

        return {
            "status": "NOT_FOUND",
            "source": "gnomAD",
            "variant_id": variant_id
        }

    return {
        "status": "FOUND",
        "source": "gnomAD",
        "variant": variant
    }


def retrieve_gnomad_evidence(
    variant_id: str
) -> Dict[str, Any]:

    result = get_gnomad_variant(
        variant_id
    )

    if result["status"] != "FOUND":
        return result

    variant = result["variant"]

    return {
        "status": "FOUND",

        "source": "gnomAD",

        "variant": {
            "variant_id": variant.get(
                "variant_id"
            ),
            "rsids": variant.get(
                "rsids",
                []
            ),
            "reference_genome": variant.get(
                "reference_genome"
            ),
            "chromosome": variant.get(
                "chrom"
            ),
            "position": variant.get(
                "pos"
            ),
            "reference": variant.get(
                "ref"
            ),
            "alternate": variant.get(
                "alt"
            ),
        },

        "genome": variant.get(
            "genome"
        ),

        "exome": variant.get(
            "exome"
        ),

        "metadata": {
            "dataset": "gnomad_r4",
            "source": "gnomAD"
        }
    }