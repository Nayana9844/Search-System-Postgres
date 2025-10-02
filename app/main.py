"""
app/main.py
FastAPI entrypoint that wires db pool, search functions, and serves frontend.
"""

import os
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import List

from .db import get_pool, close_pool
from .search import prefix_search, substring_search, fulltext_search, fuzzy_search

app = FastAPI(title="Medicine Search API")

# CORS (optional, if frontend served separately)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Serve static files (index.html + JS + CSS)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.on_event("startup")
async def startup():
    await get_pool()

@app.on_event("shutdown")
async def shutdown():
    await close_pool()

# Serve frontend index.html
@app.get("/")
async def root():
    return FileResponse(os.path.join("static", "index.html"))

# ---------------- API ROUTES ---------------- #

@app.get("/search/prefix")
async def api_prefix(q: str = Query(..., min_length=1), limit: int = Query(50, gt=0, lt=501)):
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await prefix_search(conn, q, limit)
        return [dict(r) for r in rows]

@app.get("/search/substring")
async def api_substring(q: str = Query(..., min_length=1), limit: int = Query(50, gt=0, lt=501)):
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await substring_search(conn, q, limit)
        return [dict(r) for r in rows]

@app.get("/search/fulltext")
async def api_fulltext(q: str = Query(..., min_length=1), limit: int = Query(50, gt=0, lt=501)):
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await fulltext_search(conn, q, limit)
        return [dict(r) for r in rows]

@app.get("/search/fuzzy")
async def api_fuzzy(q: str = Query(..., min_length=1), limit: int = Query(50, gt=0, lt=501)):
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await fuzzy_search(conn, q, limit)
        return [dict(r) for r in rows]
