-- ============================================================
-- Enable required PostgreSQL extensions
-- ============================================================
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS unaccent;

-- ============================================================
-- Drop old table (for clean setup)
-- ============================================================
DROP TABLE IF EXISTS medicines CASCADE;

-- ============================================================
-- Medicines table with sku_id as PRIMARY KEY
-- ============================================================
CREATE TABLE medicines (
    sku_id TEXT PRIMARY KEY,
    name TEXT,
    manufacturer_name TEXT,
    marketer_name TEXT,
    type TEXT,
    price NUMERIC,
    pack_size_label TEXT,
    short_composition TEXT,
    is_discontinued BOOLEAN,
    available BOOLEAN
);

-- ============================================================
-- Indexes for fast searching
-- ============================================================

-- Prefix search (fast "starts with" lookups)
CREATE INDEX idx_medicines_name_prefix 
    ON medicines (name text_pattern_ops);

-- Substring search (ILIKE or %query%)
CREATE INDEX idx_medicines_name_trgm 
    ON medicines USING gin (name gin_trgm_ops);

-- Full-text search (on name, composition, and type)
ALTER TABLE medicines 
ADD COLUMN tsv tsvector GENERATED ALWAYS AS (
    setweight(to_tsvector('english', coalesce(name, '')), 'A') ||
    setweight(to_tsvector('english', coalesce(short_composition, '')), 'B') ||
    setweight(to_tsvector('english', coalesce(type, '')), 'C')
) STORED;

CREATE INDEX idx_medicines_tsv 
    ON medicines USING gin(tsv);

-- Fuzzy search (typo-tolerant search with pg_trgm)
CREATE INDEX idx_medicines_name_fuzzy 
    ON medicines USING gin (name gin_trgm_ops);
