"""
benchmark.py

Simple benchmark runner that executes queries against the API and prints latency stats.
"""

import argparse
import json
import time
import statistics
from pathlib import Path
import httpx

def run_queries(base_url: str, endpoint: str, queries: dict, repeats: int = 10):
    client = httpx.Client(timeout=30.0)
    results = {}
    for k, q in queries.items():
        latencies = []
        # Warmup 1 request
        client.get(f"{base_url}{endpoint}", params={"q": q, "limit": 50})
        for _ in range(repeats):
            t0 = time.perf_counter()
            r = client.get(f"{base_url}{endpoint}", params={"q": q, "limit": 50})
            t1 = time.perf_counter()
            if r.status_code != 200:
                print("WARN: non-200", k, r.status_code, r.text)
            latencies.append((t1 - t0) * 1000.0)
        results[k] = {
            "query": q,
            "count": len(latencies),
            "min_ms": min(latencies),
            "max_ms": max(latencies),
            "p50_ms": statistics.median(latencies),
            "p95_ms": sorted(latencies)[int(len(latencies)*0.95)-1] if len(latencies) > 1 else latencies[0],
            "all_ms": latencies
        }
    client.close()
    return results

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--base-url", default="http://127.0.0.1:8000")
    p.add_argument("--endpoint", default="/search/fussy")
    p.add_argument("--queries-file", default="benchmark_queries.json")
    p.add_argument("--repeats", type=int, default=10)
    a = p.parse_args()

    queries = json.loads(Path(a.queries_file).read_text())
    out = run_queries(a.base_url, a.endpoint, queries, a.repeats)
    print(json.dumps(out, indent=2))
