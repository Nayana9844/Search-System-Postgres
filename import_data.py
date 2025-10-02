import os
import json
import psycopg2
from psycopg2.extras import execute_values

# ============================================================
# Database connection
# ============================================================
conn = psycopg2.connect(
    dbname="medicine2",
    user="meduser1",
    password="nayana",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

# ============================================================
# Path to dataset folder (update this if needed)
# ============================================================
DATA_DIR = r"C:\Users\LENOVO\Contacts\Downloads\DB_Dataset\DB_Dataset\data"

# ============================================================
# Insert SQL with UPSERT (sku_id is PRIMARY KEY)
# ============================================================
INSERT_SQL = """
INSERT INTO medicines (
    sku_id, name, manufacturer_name, marketer_name,
    type, price, pack_size_label, short_composition,
    is_discontinued, available
)
VALUES %s
ON CONFLICT (sku_id) DO UPDATE SET
    name = EXCLUDED.name,
    manufacturer_name = EXCLUDED.manufacturer_name,
    marketer_name = EXCLUDED.marketer_name,
    type = EXCLUDED.type,
    price = EXCLUDED.price,
    pack_size_label = EXCLUDED.pack_size_label,
    short_composition = EXCLUDED.short_composition,
    is_discontinued = EXCLUDED.is_discontinued,
    available = EXCLUDED.available;
"""

# ============================================================
# Normalize a record before inserting
# ============================================================
def normalize_record(record):
    """Ensure types and missing values are handled safely"""
    return (
        record.get("sku_id"),
        record.get("name"),
        record.get("manufacturer_name"),
        record.get("marketer_name"),
        record.get("type"),
        float(record["price"]) if record.get("price") not in (None, "", "null") else None,
        record.get("pack_size_label"),
        record.get("short_composition"),
        bool(record.get("is_discontinued", False)),
        bool(record.get("available", True))
    )

# ============================================================
# Import all JSON files
# ============================================================
for filename in os.listdir(DATA_DIR):
    if filename.endswith(".json"):
        file_path = os.path.join(DATA_DIR, filename)
        print(f"📥 Importing {file_path} ...")

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Handle case: JSON might be wrapped like {"medicines": [...]}
        if isinstance(data, dict) and "medicines" in data:
            data = data["medicines"]

        # Normalize and filter out invalid records
        rows = [normalize_record(r) for r in data if r.get("sku_id")]

        # Batch insert
        BATCH_SIZE = 1000
        for i in range(0, len(rows), BATCH_SIZE):
            batch = rows[i:i + BATCH_SIZE]

            # Deduplicate within batch (avoid ON CONFLICT errors)
            seen = set()
            unique_batch = []
            for row in batch:
                if row[0] not in seen:  # row[0] = sku_id
                    seen.add(row[0])
                    unique_batch.append(row)

            if unique_batch:  # Only insert if not empty
                execute_values(cur, INSERT_SQL, unique_batch)
                conn.commit()
                print(f"✅ Inserted {i + len(unique_batch)} rows so far...")

# ============================================================
# Close connection
# ============================================================
cur.close()
conn.close()
print("🎉 All JSON files imported successfully!")
