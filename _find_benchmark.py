"""Find the COGNEX-5 benchmark and get its leaderboard."""
import json
import urllib.request
import os

TOKEN = os.environ.get("KAGGLE_API_TOKEN", "KGAT_61391708ae63a9e6c10fe6776f440c8c")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
BASE = "https://www.kaggle.com"

def api_get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        resp = urllib.request.urlopen(req)
        return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:500]
        if "<html" in body.lower():
            body = "(HTML page)"
        print(f"  HTTP {e.code} for {url}: {body}")
        return None

# Step 1: List all benchmarks and find taiwofeyijimi's
print("=== Searching for COGNEX-5 benchmark ===")
data = api_get(f"{BASE}/api/i/benchmarks.BenchmarkService/ListBenchmarks")
if not data:
    print("Failed to list benchmarks")
    exit(1)

benchmarks = data.get("benchmarks", [])
print(f"Total benchmarks listed: {len(benchmarks)}")

# Find taiwofeyijimi's benchmark
target = None
for b in benchmarks:
    # Check owner
    task = b.get("task", {})
    owner = task.get("ownerUser", {}).get("userName", "")
    version = b.get("version", {})
    name = b.get("name", "")
    slug = b.get("slug", "")
    bench_id = b.get("id", "")
    
    if "taiwo" in owner.lower() or "cognex" in name.lower() or "cognex" in slug.lower():
        print(f"\nFOUND: id={bench_id}, name={name}, slug={slug}, owner={owner}")
        print(json.dumps(b, indent=2, ensure_ascii=False)[:3000])
        target = b

if not target:
    # Maybe it's on a different page or filtered
    print("\nNot found in first page. Searching by user...")
    # Try to search with owner filter
    for b in benchmarks:
        task = b.get("task", {})
        owner = task.get("ownerUser", {}).get("userName", "")
        name = b.get("name", "")
        bv = b.get("version", {})
        tv = bv.get("taskVersion", {})
        tv_owner = tv.get("ownerUser", {}).get("userName", "")
        if "taiwo" in owner.lower() or "taiwo" in tv_owner.lower():
            print(f"  Found by owner: {name} (id={b.get('id')})")
            target = b
    
    if not target:
        # Print all benchmark names/owners so user can identify
        print("\nAll benchmarks:")
        for b in benchmarks:
            task = b.get("task", {})
            owner = task.get("ownerUser", {}).get("userName", "")
            name = b.get("name", "")
            slug = b.get("slug", "")
            print(f"  id={b.get('id')}, name={name}, slug={slug}, owner={owner}")

if target:
    bench_id = target.get("id")
    bench_slug = target.get("slug", "")
    version_id = target.get("version", {}).get("id", "")
    task_id = target.get("task", {}).get("id", "")
    task_version_id = target.get("task", {}).get("version", {}).get("id", "")
    
    print(f"\n=== Trying to get leaderboard for benchmark {bench_id} ({bench_slug}) ===")
    
    # Try various leaderboard endpoints
    urls = [
        f"{BASE}/api/v1/benchmarks/{bench_id}/leaderboard",
        f"{BASE}/api/v1/benchmarks/{bench_slug}/leaderboard",
        f"{BASE}/api/i/benchmarks.BenchmarkVersionService/GetLeaderboard?benchmarkVersionId={version_id}",
        f"{BASE}/api/i/benchmarks.BenchmarkVersionService/GetLeaderboard?benchmarkId={bench_id}",
    ]
    
    for url in urls:
        print(f"\n  Trying: {url}")
        result = api_get(url)
        if result:
            print(f"  SUCCESS!")
            print(json.dumps(result, indent=2, ensure_ascii=False)[:5000])
            break
