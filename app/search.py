"""
app/search.py

Search helper functions for different strategies:
- prefix search
- substring search
- fulltext search
- fuzzy search (pg_trgm)
"""

from asyncpg import Connection

# Default trigram similarity threshold
PG_TRGM_SIMILARITY = 0.3


async def prefix_search(conn: Connection, q: str, limit: int = 20):
    """
    Prefix search: matches words starting with the query
    """
    rows = await conn.fetch(
        """
        SELECT sku_id, name, type, manufacturer_name, marketer_name, short_composition, price, available
        FROM medicines
        WHERE name ILIKE $1 || '%'
        ORDER BY name ASC
        LIMIT $2
        """,
        q, limit
    )
    return rows


async def substring_search(conn: Connection, q: str, limit: int = 20):
    """
    Substring search: matches anywhere in the name
    """
    rows = await conn.fetch(
        """
        SELECT sku_id, name, type, manufacturer_name, marketer_name, short_composition, price, available
        FROM medicines
        WHERE name ILIKE '%' || $1 || '%'
        ORDER BY name ASC
        LIMIT $2
        """,
        q, limit
    )
    return rows


async def fulltext_search(conn: Connection, q: str, limit: int = 20):
    """
    Full-text search using PostgreSQL to_tsvector / plainto_tsquery
    """
    rows = await conn.fetch(
        """
        SELECT sku_id, name, type, manufacturer_name, marketer_name, short_composition, price, available,
               ts_rank_cd(to_tsvector('english', name), plainto_tsquery('english', $1)) AS rank
        FROM medicines
        WHERE to_tsvector('english', name) @@ plainto_tsquery('english', $1)
        ORDER BY rank DESC
        LIMIT $2
        """,
        q, limit
    )
    return rows


async def fuzzy_search(conn: Connection, q: str, limit: int = 20):
    """
    Fuzzy search using pg_trgm extension
    """
    # Set similarity threshold directly (cannot use $1 here)
    await conn.execute(f"SET LOCAL pg_trgm.similarity_threshold = {PG_TRGM_SIMILARITY}")

    rows = await conn.fetch(
        """
        SELECT sku_id, name, type, manufacturer_name, marketer_name, short_composition, price, available,
               similarity(name, $1) AS sim
        FROM medicines
        WHERE name % $1
        ORDER BY sim DESC
        LIMIT $2
        """,
        q, limit
    )
    return rows
