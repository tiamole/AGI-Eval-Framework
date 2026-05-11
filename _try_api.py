"""Try various Kaggle API endpoints to get benchmark leaderboard data."""
import json
import urllib.request
import os

TOKEN = os.environ.get("KAGGLE_API_TOKEN", "KGAT_61391708ae63a9e6c10fe6776f440c8c")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

def try_url(url, label=""):
    print(f"\n{'='*60}")
    print(f"Trying: {label or url}")
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        resp = urllib.request.urlopen(req)
        ct = resp.headers.get("Content-Type", "")
        data = resp.read()
        print(f"  Status: 200, Content-Type: {ct}, Size: {len(data)}")
        if "json" in ct or data[:1] in [b"{", b"["]:
            jdata = json.loads(data)
            print(json.dumps(jdata, indent=2, ensure_ascii=False)[:3000])
            return jdata
        else:
            print(f"  Raw: {data[:500]}")
            return data
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        # Strip HTML
        if "<html" in body.lower():
            body = "(HTML page)"
        print(f"  HTTP {e.code}: {body}")
        return None
    except Exception as e:
        print(f"  Error: {e}")
        return None

BASE = "https://www.kaggle.com"

# V1 API endpoints for benchmarks
endpoints = [
    # Benchmarks API
    f"{BASE}/api/v1/benchmarks",
    f"{BASE}/api/v1/benchmarks/list",
    f"{BASE}/api/v1/benchmarks/taiwofeyijimi/cognex5-leaderboard",
    f"{BASE}/api/v1/benchmarks/taiwofeyijimi/cognex5-leaderboard/leaderboard",
    f"{BASE}/api/v1/benchmarks/taiwofeyijimi/cognex5-leaderboard/runs",
    f"{BASE}/api/v1/benchmarks/taiwofeyijimi/cognex5-leaderboard/results",
    
    # Benchmark tasks
    f"{BASE}/api/v1/benchmark-tasks",
    f"{BASE}/api/v1/benchmark-tasks/taiwofeyijimi/cognex5-leaderboard",
    
    # Personal benchmarks
    f"{BASE}/api/v1/personal-benchmarks",
    f"{BASE}/api/v1/personal-benchmarks/taiwofeyijimi",
    f"{BASE}/api/v1/personal-benchmarks/taiwofeyijimi/cognex5-leaderboard",
    
    # Kernels - try to list versions
    f"{BASE}/api/v1/kernels/taiwofeyijimi/cognex-5-benchmark",
    
    # Internal API (used by frontend)
    f"{BASE}/api/i/benchmarks.BenchmarkService/ListBenchmarks",
]

for ep in endpoints:
    try_url(ep)

# Try POST requests for gRPC-style endpoints
print("\n\n=== Trying POST endpoints ===")
post_endpoints = [
    (f"{BASE}/api/i/benchmarks.BenchmarkService/ListBenchmarks", "{}"),
    (f"{BASE}/api/i/benchmarks.BenchmarkService/GetBenchmark", json.dumps({"owner": "taiwofeyijimi", "slug": "cognex5-leaderboard"})),
    (f"{BASE}/api/i/benchmarks.BenchmarkService/GetLeaderboard", json.dumps({"owner": "taiwofeyijimi", "slug": "cognex5-leaderboard"})),
    (f"{BASE}/api/i/benchmarks.BenchmarkTaskService/ListBenchmarkTaskRuns", json.dumps({"owner": "taiwofeyijimi", "slug": "cognex5-leaderboard"})),
]

for url, body in post_endpoints:
    print(f"\n{'='*60}")
    print(f"POST: {url}")
    print(f"Body: {body[:100]}")
    try:
        req = urllib.request.Request(url, data=body.encode("utf-8"), headers=HEADERS, method="POST")
        resp = urllib.request.urlopen(req)
        data = resp.read()
        print(f"  Status: 200, Size: {len(data)}")
        jdata = json.loads(data)
        print(json.dumps(jdata, indent=2, ensure_ascii=False)[:3000])
    except urllib.error.HTTPError as e:
        body_resp = e.read().decode("utf-8", errors="replace")[:300]
        if "<html" in body_resp.lower():
            body_resp = "(HTML page)"
        print(f"  HTTP {e.code}: {body_resp}")
    except Exception as e:
        print(f"  Error: {e}")
