"""Call the internal Kaggle Benchmark API with proper task slug format."""
import json
import urllib.request
import os

TOKEN = os.environ.get("KAGGLE_API_TOKEN", "KGAT_61391708ae63a9e6c10fe6776f440c8c")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}

def post_api(path, body_dict):
    url = f"https://www.kaggle.com/api/i/{path}"
    body = json.dumps(body_dict).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=HEADERS, method="POST")
    try:
        resp = urllib.request.urlopen(req)
        data = resp.read()
        result = json.loads(data)
        return result
    except urllib.error.HTTPError as e:
        body_resp = e.read().decode("utf-8", errors="replace")[:500]
        if "<html" in body_resp.lower():
            body_resp = "(HTML 404)"
        print(f"  HTTP {e.code}: {body_resp}")
        return None

def get_api(path):
    url = f"https://www.kaggle.com/api/i/{path}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        resp = urllib.request.urlopen(req)
        return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body_resp = e.read().decode("utf-8", errors="replace")[:500]
        if "<html" in body_resp.lower():
            body_resp = "(HTML 404)"
        print(f"  HTTP {e.code}: {body_resp}")
        return None

# The SDK uses camelCase field names in the JSON body
# ApiBenchmarkTaskSlug -> {ownerSlug, taskSlug, versionNumber}

# Service names to try (the web uses different naming than SDK):
# SDK: benchmarks.BenchmarkTasksApiService  
# Web: the ListBenchmarks worked via GET on benchmarks.BenchmarkService

# Try various service/method combos with POST
print("=== POST-based endpoints ===")
task_slug_body = {
    "taskSlug": {
        "ownerSlug": "taiwofeyijimi",
        "taskSlug": "cognex5-leaderboard"
    }
}

task_slug_body2 = {
    "taskSlug": {
        "ownerSlug": "taiwofeyijimi",
        "taskSlug": "cognex5_leaderboard"
    }
}

endpoints = [
    # BenchmarkTasksApiService (SDK naming)
    ("benchmarks.BenchmarkTasksApiService/ListBenchmarkTaskRuns", task_slug_body),
    ("benchmarks.BenchmarkTasksApiService/ListBenchmarkTaskRuns", task_slug_body2),
    ("benchmarks.BenchmarkTasksApiService/GetBenchmarkTask", {"slug": {"ownerSlug": "taiwofeyijimi", "taskSlug": "cognex5-leaderboard"}}),
    
    # Try BenchmarkTaskRunService (different service name)
    ("benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns", task_slug_body),
    ("benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns", task_slug_body2),
    ("benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns", {"filter": task_slug_body}),
    ("benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns", {"filter": {"taskSlug": {"ownerSlug": "taiwofeyijimi", "taskSlug": "cognex5-leaderboard"}}}),
    
    # BenchmarkVersionService
    ("benchmarks.BenchmarkVersionService/GetLeaderboard", {"ownerSlug": "taiwofeyijimi", "benchmarkSlug": "cognex5-leaderboard"}),
    ("benchmarks.BenchmarkVersionService/GetLeaderboard", {"benchmarkSlug": {"ownerSlug": "taiwofeyijimi", "slug": "cognex5-leaderboard"}}),
    
    # BenchmarkService
    ("benchmarks.BenchmarkService/GetBenchmark", {"ownerSlug": "taiwofeyijimi", "benchmarkSlug": "cognex5-leaderboard"}),
    ("benchmarks.BenchmarkService/GetBenchmark", {"slug": "cognex5-leaderboard", "ownerSlug": "taiwofeyijimi"}),
]

for path, body in endpoints:
    print(f"\nPOST {path}")
    print(f"  Body: {json.dumps(body)[:200]}")
    result = post_api(path, body)
    if result:
        out = json.dumps(result, indent=2, ensure_ascii=False)
        if len(out) > 5000:
            out = out[:5000] + "..."
        print(f"  SUCCESS! {out}")
        
        # Save if it's a leaderboard or runs result
        with open(f"_api_result_{path.split('/')[-1]}.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

# Also try GET with task slug in URL
print("\n\n=== GET-based endpoints ===")
get_endpoints = [
    "benchmarks.BenchmarkTasksApiService/GetBenchmarkTask?slug.ownerSlug=taiwofeyijimi&slug.taskSlug=cognex5-leaderboard",
    "benchmarks.BenchmarkTasksApiService/ListBenchmarkTaskRuns?taskSlug.ownerSlug=taiwofeyijimi&taskSlug.taskSlug=cognex5-leaderboard",
    "benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns?taskSlug.ownerSlug=taiwofeyijimi&taskSlug.taskSlug=cognex5-leaderboard",
]

for path in get_endpoints:
    print(f"\nGET {path[:100]}")
    result = get_api(path)
    if result:
        out = json.dumps(result, indent=2, ensure_ascii=False)
        if len(out) > 5000:
            out = out[:5000] + "..."
        print(f"  SUCCESS! {out}")
