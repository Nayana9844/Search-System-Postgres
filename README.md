# 📘 Medicine Search System

A high-performance medicine search system built with **FastAPI**, **PostgreSQL**, and **pg_trgm** for efficient searching.  
Supports multiple search strategies:  
- **Prefix search**  
- **Substring search**  
- **Fulltext search**  
- **Fuzzy (approximate) search**  

---

## ⚙️ Requirements

- **Python**: 3.9+  
- **PostgreSQL**: 13+  
- Installed extensions: `pg_trgm`, `btree_gin`  

---

## 📦 Installation

### 1. Clone repository
```bash
git clone https://github.com/yourusername/medicine-search.git
cd medicine-search
```

### 2. Create and activate virtual environment
```bash
python -m venv venv
source venv/bin/activate       # Linux/Mac
venv\Scripts\activate          # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

If you don’t have a `requirements.txt`, install manually:
```bash
pip install fastapi uvicorn asyncpg psycopg2-binary python-dotenv
```

---

## 🗄️ Database Setup

1. Create a PostgreSQL database:
```sql
CREATE DATABASE medicines_db;
```

2. Enable required extensions:
```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS btree_gin;
```

3. Create your medicines table (example schema):
```sql
CREATE TABLE medicines (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    sku_id TEXT,
    type TEXT,
    manufacturer_name TEXT,
    marketer_name TEXT,
    short_composition TEXT,
    price NUMERIC,
    available BOOLEAN
);
```

4. Add indexes for performance:
```sql
-- Prefix search
CREATE INDEX IF NOT EXISTS idx_medicines_name_prefix
ON medicines (name text_pattern_ops);

-- Substring + fuzzy search
CREATE INDEX IF NOT EXISTS idx_medicines_name_trgm
ON medicines USING gin (name gin_trgm_ops);

-- Fulltext search
CREATE INDEX IF NOT EXISTS idx_medicines_name_fts
ON medicines USING gin (to_tsvector('english', name));
```

---

## 🚀 Run the Application

### 1. Backend (FastAPI)
Edit `app/config.py` (or `.env`) to include your PostgreSQL connection string:
```
DATABASE_URL=postgresql://username:password@localhost:5432/medicines_db
```

Run the server:
```bash
uvicorn app.main:app --reload --port 8000
```

Server will be available at:  
👉 `http://127.0.0.1:8000`

---

### 2. Frontend (Static HTML)

Open `index.html` with **Live Server** (or serve via any static server like nginx).  
By default it runs on:  
👉 `http://127.0.0.1:5500`

---

## 🔎 API Endpoints

- **Prefix search**
  ```
  GET http://127.0.0.1:8000/search/prefix?q=Aspirin&limit=20
  ```

- **Substring search**
  ```
  GET http://127.0.0.1:8000/search/substring?q=Aspirin&limit=20
  ```

- **Fulltext search**
  ```
  GET http://127.0.0.1:8000/search/fulltext?q=Aspirin&limit=20
  ```

- **Fuzzy search**
  ```
  GET http://127.0.0.1:8000/search/fuzzy?q=Asprin&limit=20
  ```

---

## 🖥️ Frontend UI

The frontend allows you to:

- Enter a medicine name in the search box  
- Select search type (`prefix`, `substring`, `fulltext`, `fuzzy`)  
- Display results in cards with:  
  - Name  
  - SKU  
  - Type  
  - Manufacturer  
  - Marketer  
  - Composition  
  - Price & availability  

---

## ⚡ Performance Optimizations

- `pg_trgm` index for substring + fuzzy searches  
- `text_pattern_ops` index for prefix searches  
- `GIN` full-text index for multi-word queries  
- Asynchronous queries with `asyncpg`  

---

## 📊 Benchmarking

Run fixed query set (`Aspirin`, `Paracetamol`, `Atorvastatin`, `Avastin`, `Metformin Hydrochloride`) with:

```sql
EXPLAIN ANALYZE SELECT * FROM medicines WHERE name ILIKE 'Aspirin%';
```

See [`benchmark.md`](./benchmark.md) for sample performance results.

---

✅ That’s it! Your system should now be running with **frontend on port 5500** and **backend on port 8000**.
