"""Try more body format variations for BenchmarkTaskRunService."""
import json
import urllib.request
import os

TOKEN = os.environ.get("KAGGLE_API_TOKEN", "KGAT_61391708ae63a9e6c10fe6776f440c8c")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
URL = "https://www.kaggle.com/api/i/benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns"

def post(body):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(URL, data=data, headers=HEADERS, method="POST")
    try:
        resp = urllib.request.urlopen(req)
        result = json.loads(resp.read())
        return result
    except urllib.error.HTTPError as e:
        resp_body = e.read().decode("utf-8", errors="replace")[:500]
        if "<html" in resp_body.lower():
            resp_body = "(HTML)"
        return f"HTTP {e.code}: {resp_body}"

# The error says "Filter must be provided" - try many filter format variations
bodies = [
    # Direct filter field
    {"filter": "taiwofeyijimi/cognex5-leaderboard"},
    {"filter": {"task_slug": "taiwofeyijimi/cognex5-leaderboard"}},
    {"filter": {"taskSlug": "taiwofeyijimi/cognex5-leaderboard"}},
    {"filter": {"owner_slug": "taiwofeyijimi", "task_slug": "cognex5-leaderboard"}},
    {"filter": {"ownerSlug": "taiwofeyijimi", "taskSlug": "cognex5-leaderboard"}},
    {"filter": {"ownerSlug": "taiwofeyijimi", "benchmarkTaskSlug": "cognex5-leaderboard"}},
    {"filter": {"benchmarkId": 0}},  # try with a number
    
    # Nested slug structure
    {"filter": {"slug": {"ownerSlug": "taiwofeyijimi", "taskSlug": "cognex5-leaderboard"}}},
    {"filter": {"slug": "taiwofeyijimi/cognex5-leaderboard"}},
    
    # benchmarkVersionId based (from the leaderboard API error message)
    {"filter": {"benchmarkVersionId": 1}},
    {"benchmarkVersionId": 1},
    
    # Try with taskVersionId
    {"filter": {"taskVersionId": 1}},
    {"filter": {"task_version_id": 1}},
    
    # Try various owner/benchmark combos
    {"filter": {"benchmarkOwnerSlug": "taiwofeyijimi", "benchmarkSlug": "cognex5-leaderboard"}},
    {"filter": {"benchmark_owner_slug": "taiwofeyijimi", "benchmark_slug": "cognex5-leaderboard"}},
    
    # Broad filter - just owner
    {"filter": {"ownerSlug": "taiwofeyijimi"}},
    {"filter": {"owner_slug": "taiwofeyijimi"}},
    
    # Google protobuf style
    {"taskSlug": {"ownerSlug": "taiwofeyijimi", "taskSlug": "cognex5-leaderboard"}, "pageSize": 50},
    {"task_slug": {"owner_slug": "taiwofeyijimi", "task_slug": "cognex5-leaderboard"}, "page_size": 50},
]

for body in bodies:
    result = post(body)
    status = "ERROR" if isinstance(result, str) else "OK"
    if status == "OK":
        print(f">>> SUCCESS with body: {json.dumps(body)}")
        out = json.dumps(result, indent=2, ensure_ascii=False)
        if len(out) > 3000:
            out = out[:3000] + "..."
        print(out)
        with open("_benchmark_runs.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        break
    elif "400" in result and "Filter" in result:
        pass  # Same error, skip printing
    else:
        print(f"  {json.dumps(body)[:100]} -> {result[:200]}")

# Also try the GetBenchmark endpoint
print("\n\n=== GetBenchmark ===")
URL2 = "https://www.kaggle.com/api/i/benchmarks.BenchmarkService/GetBenchmark"
get_bodies = [
    {"id": 1},
    {"slug": "cognex5-leaderboard"},
    {"ownerSlug": "taiwofeyijimi"},
    {"name": "cognex5-leaderboard"},
    {"benchmarkSlug": "cognex5-leaderboard"},
    {"ownerSlug": "taiwofeyijimi", "slug": "cognex5-leaderboard"},
]
for body in get_bodies:
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(URL2, data=data, headers=HEADERS, method="POST")
    try:
        resp = urllib.request.urlopen(req)
        result = json.loads(resp.read())
        print(f">>> SUCCESS with: {json.dumps(body)}")
        out = json.dumps(result, indent=2, ensure_ascii=False)[:3000]
        print(out)
        break
    except urllib.error.HTTPError as e:
        resp_body = e.read().decode("utf-8", errors="replace")[:300]
        if "<html" in resp_body.lower():
            resp_body = "(HTML)"
        if "400" in str(e.code):
            print(f"  {json.dumps(body)[:80]} -> HTTP {e.code}: {resp_body[:100]}")
