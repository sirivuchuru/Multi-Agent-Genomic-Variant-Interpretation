from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class VariantCoordinates(BaseModel):
    """
    Canonical genomic representation of a variant.

    Coordinates are always 1-based in this model.
    """

    model_config = ConfigDict(extra="forbid")

    chromosome: str = Field(
        ...,
        description="Chromosome identifier, e.g. 12"
    )

    position: int = Field(
        ...,
        gt=0,
        description="1-based genomic position"
    )

    reference: str = Field(
        ...,
        min_length=1,
        description="Reference allele"
    )

    alternate: str = Field(
        ...,
        min_length=1,
        description="Alternate allele"
    )

    genome_build: str = Field(
        ...,
        description="Reference genome assembly, e.g. GRCh38"
    )


class VariantIdentifiers(BaseModel):
    """
    Database and standard identifiers for a variant.
    """

    model_config = ConfigDict(extra="forbid")

    rsid: Optional[str] = None

    clinvar_variation_id: Optional[str] = None

    clinvar_vcv: Optional[str] = None

    clinvar_rcvs: List[str] = Field(
        default_factory=list
    )

    spdi: Optional[str] = None

    hgvs_genomic: List[str] = Field(
        default_factory=list
    )

    hgvs_coding: List[str] = Field(
        default_factory=list
    )

    hgvs_protein: List[str] = Field(
        default_factory=list
    )


class VariantAnnotation(BaseModel):
    """
    Biological annotation associated with a variant.
    """

    model_config = ConfigDict(extra="forbid")

    gene_symbol: Optional[str] = None

    gene_id: Optional[str] = None

    transcript: Optional[str] = None

    consequence: Optional[str] = None

    protein_change: Optional[str] = None

    variant_type: Optional[str] = None


class NormalizedVariant(BaseModel):
    """
    Canonical internal representation of a genomic variant.

    This model is the common data contract used by
    validation, normalization, database retrieval,
    evidence storage, and RAG components.
    """

    model_config = ConfigDict(extra="forbid")

    coordinates: VariantCoordinates

    identifiers: VariantIdentifiers = Field(
        default_factory=VariantIdentifiers
    )

    annotation: VariantAnnotation = Field(
        default_factory=VariantAnnotation
    )

    source: Optional[str] = None

    validation_status: str = "PENDING"

    normalization_status: str = "PENDING"

    validation_errors: List[str] = Field(
        default_factory=list
    )

    normalization_notes: List[str] = Field(
        default_factory=list
    )

    @property
    def variant_key(self) -> str:
        """
        Canonical internal variant key.

        Uses the 1-based genomic representation.
        """

        return (
            f"{self.coordinates.genome_build}:"
            f"{self.coordinates.chromosome}:"
            f"{self.coordinates.position}:"
            f"{self.coordinates.reference}:"
            f"{self.coordinates.alternate}"
        )

    @property
    def gnomad_variant_id(self) -> str:
        """
        gnomAD-style variant identifier.

        gnomAD uses:
        chromosome-position-reference-alternate
        """

        return (
            f"{self.coordinates.chromosome}-"
            f"{self.coordinates.position}-"
            f"{self.coordinates.reference}-"
            f"{self.coordinates.alternate}"
        )