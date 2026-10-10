SCHEMA_SQL = """

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS variants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    variant_key TEXT NOT NULL UNIQUE,

    chromosome TEXT NOT NULL,
    position INTEGER NOT NULL,

    reference TEXT NOT NULL,
    alternate TEXT NOT NULL,

    genome_build TEXT NOT NULL,

    gene_symbol TEXT,
    gene_id TEXT,

    consequence TEXT,
    protein_change TEXT,
    variant_type TEXT,

    source TEXT,

    validation_status TEXT,
    normalization_status TEXT,

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS variant_identifiers (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    variant_id INTEGER NOT NULL,

    identifier_type TEXT NOT NULL,
    identifier_value TEXT NOT NULL,

    FOREIGN KEY (
        variant_id
    )
    REFERENCES variants(id)
    ON DELETE CASCADE,

    UNIQUE (
        variant_id,
        identifier_type,
        identifier_value
    )
);


CREATE TABLE IF NOT EXISTS evidence_units (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    evidence_id TEXT NOT NULL UNIQUE,

    variant_id INTEGER NOT NULL,

    source TEXT NOT NULL,

    evidence_type TEXT NOT NULL,

    classification TEXT,

    condition_name TEXT,
    condition_id TEXT,

    review_status TEXT,

    evidence_text TEXT,

    evidence_strength REAL,
    relevance_score REAL,
    conflict_score REAL,
    source_reliability REAL,

    created_at TEXT DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (
        variant_id
    )
    REFERENCES variants(id)
    ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS evidence_provenance (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    evidence_unit_id INTEGER NOT NULL,

    source_name TEXT NOT NULL,

    source_record_id TEXT,

    source_url TEXT,

    retrieved_at TEXT,

    metadata TEXT,

    FOREIGN KEY (
        evidence_unit_id
    )
    REFERENCES evidence_units(id)
    ON DELETE CASCADE
);


CREATE INDEX IF NOT EXISTS idx_variants_variant_key
ON variants(variant_key);


CREATE INDEX IF NOT EXISTS idx_variant_identifiers_value
ON variant_identifiers(identifier_value);


CREATE INDEX IF NOT EXISTS idx_evidence_variant
ON evidence_units(variant_id);


CREATE INDEX IF NOT EXISTS idx_evidence_source
ON evidence_units(source);


CREATE INDEX IF NOT EXISTS idx_evidence_classification
ON evidence_units(classification);


CREATE INDEX IF NOT EXISTS idx_evidence_condition
ON evidence_units(condition_name);

"""