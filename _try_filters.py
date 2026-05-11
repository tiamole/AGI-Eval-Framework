"""Try BenchmarkTaskRunService with proper filters."""
import json
import urllib.request
import os

TOKEN = os.environ.get("KAGGLE_API_TOKEN", "KGAT_61391708ae63a9e6c10fe6776f440c8c")
BASE = "https://www.kaggle.com"

def try_request(url, method="GET", body=None, label=""):
    headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
    data = body.encode("utf-8") if body else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        resp = urllib.request.urlopen(req)
        result = resp.read()
        try:
            jdata = json.loads(result)
            out = json.dumps(jdata, indent=2, ensure_ascii=False)
            print(f"  OK ({len(result)} bytes)")
            print(out[:5000])
            return jdata
        except:
            print(f"  OK: {len(result)} bytes (binary)")
            return result
    except urllib.error.HTTPError as e:
        body_resp = e.read().decode("utf-8", errors="replace")[:500]
        if "<html" in body_resp.lower() or "<!doctype" in body_resp.lower():
            body_resp = "(HTML page)"
        print(f"  HTTP {e.code}: {body_resp}")
        return None

# The task version ID from the run.json is 1
# The task name is "cognex5_leaderboard"
# Owner is taiwofeyijimi

# Try GET with various filter params
print("=== GET with filter params ===")
filter_urls = [
    # Filter by owner/slug
    f"{BASE}/api/i/benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns?filter.ownerSlug=taiwofeyijimi&filter.benchmarkSlug=cognex5-leaderboard",
    f"{BASE}/api/i/benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns?filter.taskOwnerSlug=taiwofeyijimi&filter.taskSlug=cognex5-leaderboard",
    f"{BASE}/api/i/benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns?filter.taskOwnerSlug=taiwofeyijimi&filter.taskSlug=cognex5_leaderboard",
    # Filter by task version
    f"{BASE}/api/i/benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns?filter.taskVersionId=1",
    # Try with benchmarkVersionId 
    f"{BASE}/api/i/benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns?filter.benchmarkVersionId=1",
    # With owner username
    f"{BASE}/api/i/benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns?filter.userName=taiwofeyijimi",
]

for url in filter_urls:
    short = url.split("?")[1] if "?" in url else url
    print(f"\nFilter: {short}")
    try_request(url)

# Try POST with various filter bodies
print("\n\n=== POST with filter bodies ===")
post_bodies = [
    {"filter": {"ownerSlug": "taiwofeyijimi", "benchmarkSlug": "cognex5-leaderboard"}},
    {"filter": {"taskOwnerSlug": "taiwofeyijimi", "taskSlug": "cognex5-leaderboard"}},
    {"filter": {"taskOwnerSlug": "taiwofeyijimi", "taskSlug": "cognex5_leaderboard"}},
    {"filter": {"userName": "taiwofeyijimi"}},
    {"filter": {"benchmarkOwnerSlug": "taiwofeyijimi"}},
    {"ownerSlug": "taiwofeyijimi", "benchmarkSlug": "cognex5-leaderboard"},
]

url = f"{BASE}/api/i/benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns"
for body in post_bodies:
    print(f"\nPOST body: {json.dumps(body)}")
    try_request(url, method="POST", body=json.dumps(body))

# Also try the benchmark version leaderboard with POST
print("\n\n=== POST for benchmark leaderboard ===")
lb_url = f"{BASE}/api/i/benchmarks.BenchmarkVersionService/GetLeaderboard"
lb_bodies = [
    {"ownerSlug": "taiwofeyijimi", "benchmarkSlug": "cognex5-leaderboard"},
    {"benchmarkOwnerSlug": "taiwofeyijimi", "benchmarkSlug": "cognex5-leaderboard"},
    {"ownerSlug": "taiwofeyijimi", "benchmarkSlug": "cognex5-leaderboard", "versionNumber": 1},
]
for body in lb_bodies:
    print(f"\nPOST to GetLeaderboard: {json.dumps(body)}")
    try_request(lb_url, method="POST", body=json.dumps(body))
