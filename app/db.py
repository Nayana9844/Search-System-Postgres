"""
app/db.py

Database connection pool helper using asyncpg.
"""

import os
import asyncpg
from typing import Optional

DATABASE_URL = os.getenv("DATABASE_URL") or (open(".env").read().split("=",1)[1].strip() if os.path.exists(".env") else "postgresql://meduser1:nayana@localhost:5432/medicine2")

_pool: Optional[asyncpg.pool.Pool] = None

async def get_pool(min_size: int = 1, max_size: int = 10) -> asyncpg.pool.Pool:
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(DATABASE_URL, min_size=min_size, max_size=max_size)
    return _pool

async def close_pool():
    global _pool
    if _pool:
        await _pool.close()
        _pool = None
