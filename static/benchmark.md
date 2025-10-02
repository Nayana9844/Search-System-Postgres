# Benchmark Report

This report documents the performance evaluation of the **Medicine Search API** across different query strategies.

---

## Environment

- **Database**: PostgreSQL 14+  
- **Extensions**: `pg_trgm`, `btree_gin`  
- **Client**: FastAPI with `asyncpg`  
- **Hardware**: (fill in CPU / RAM / Disk)  
- **Dataset**: ~ (N rows) in `medicines` table  

---

## Fixed Query Set

The following queries were used for benchmarking:

1. `q = 'Aspirin'` (common medicine, high selectivity)  
2. `q = 'Paracetamol'` (common, multiple formulations)  
3. `q = 'Atorvastatin'` (medium selectivity)  
4. `q = 'Avastin'` (rare, low selectivity)  
5. `q = 'Metformin Hydrochloride'` (long multi-word query)  

---

## Indexing Strategy

- **Prefix search**: `CREATE INDEX idx_medicines_name_prefix ON medicines (name text_pattern_ops);`
- **Substring search**: `CREATE INDEX idx_medicines_name_trgm ON medicines USING gin (name gin_trgm_ops);`
- **Fulltext search**: `CREATE INDEX idx_medicines_name_fts ON medicines USING gin (to_tsvector('english', name));`
- **Fuzzy search**: Reuses `gin_trgm_ops` index for efficient similarity lookup.

---

## Results

| Query Type     | Avg Latency (ms) | QPS (Throughput) | Index Used                       |
|----------------|------------------|------------------|----------------------------------|
| Prefix Search  | XX               | XX               | `text_pattern_ops`               |
| Substring      | XX               | XX               | `gin_trgm_ops`                   |
| Fulltext       | XX               | XX               | `gin(to_tsvector('english', …))` |
| Fuzzy          | XX               | XX               | `gin_trgm_ops`                   |

---

## Observations

- **Prefix Search** is fastest for highly selective queries (low latency).  
- **Substring Search** benefits strongly from trigram index; without it, scans are very slow.  
- **Fulltext Search** performs best for multi-word queries, ranking results effectively.  
- **Fuzzy Search** is slower due to similarity scoring but still efficient with `pg_trgm` index.  

---

## Conclusion

- Use **prefix** or **substring** for autocomplete-like UIs.  
- Use **fulltext** for longer queries with multiple terms.  
- Use **fuzzy** for misspellings and typos (at cost of extra latency).  
