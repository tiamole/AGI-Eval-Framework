"""Paginate through all benchmarks to find COGNEX-5."""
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
        print(f"  HTTP {e.code}: {body}")
        return None

# Paginate through all benchmarks
page = 1
all_benchmarks = []
found = None

while True:
    url = f"{BASE}/api/i/benchmarks.BenchmarkService/ListBenchmarks?pageSize=50&page={page}"
    print(f"Page {page}...")
    data = api_get(url)
    if not data:
        break
    
    benchmarks = data.get("benchmarks", [])
    if not benchmarks:
        print("  No more results")
        break
    
    for b in benchmarks:
        task = b.get("task", {})
        owner = task.get("ownerUser", {}).get("userName", "")
        name = b.get("name", "")
        slug = b.get("slug", "")
        bid = b.get("id", "")
        
        if "taiwo" in owner.lower() or "cognex" in name.lower():
            print(f"  *** FOUND: id={bid}, name={name}, slug={slug}, owner={owner}")
            found = b
        
        all_benchmarks.append({"id": bid, "name": name, "slug": slug, "owner": owner})
    
    print(f"  Got {len(benchmarks)} benchmarks (total so far: {len(all_benchmarks)})")
    
    # Check if there's a next page token
    next_token = data.get("nextPageToken", data.get("pageToken", ""))
    if next_token:
        page_param = f"&pageToken={next_token}"
        url = f"{BASE}/api/i/benchmarks.BenchmarkService/ListBenchmarks?pageSize=50{page_param}"
    else:
        page += 1
    
    if len(benchmarks) < 20:
        print("  Last page (fewer results than expected)")
        break
    
    if page > 50:  # safety limit
        break

print(f"\nTotal benchmarks found: {len(all_benchmarks)}")

if found:
    print(f"\nTarget benchmark: {json.dumps(found, indent=2, ensure_ascii=False)[:3000]}")
    
    bench_id = found["id"]
    version = found.get("version", {})
    version_id = version.get("id", "")
    task = found.get("task", {})
    task_id = task.get("id", "")
    task_vid = task.get("version", {}).get("id", "")
    
    print(f"\nBenchmark ID: {bench_id}")
    print(f"Version ID: {version_id}")
    print(f"Task ID: {task_id}")
    print(f"Task Version ID: {task_vid}")
    
    # Try leaderboard endpoints
    leaderboard_urls = [
        f"{BASE}/api/v1/benchmarks/{bench_id}/leaderboard",
        f"{BASE}/api/i/benchmarks.BenchmarkVersionService/GetLeaderboard?benchmarkVersionId={version_id}",
        f"{BASE}/api/v1/benchmarks/taiwofeyijimi/cognex5-leaderboard/leaderboard",
    ]
    
    for url in leaderboard_urls:
        print(f"\nTrying leaderboard: {url}")
        result = api_get(url)
        if result:
            print("SUCCESS!")
            # Save it
            with open("benchmark_leaderboard.json", "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(json.dumps(result, indent=2, ensure_ascii=False)[:5000])
            break
else:
    # Search with different params
    print("\nNot found. Trying direct search by owner...")
    # Try getting user's benchmarks
    search_urls = [
        f"{BASE}/api/i/benchmarks.BenchmarkService/ListBenchmarks?ownerSlug=taiwofeyijimi",
        f"{BASE}/api/i/benchmarks.BenchmarkService/ListBenchmarks?search=cognex",
        f"{BASE}/api/i/benchmarks.BenchmarkService/ListBenchmarks?userName=taiwofeyijimi",
    ]
    for url in search_urls:
        print(f"\n  Trying: {url}")
        result = api_get(url)
        if result and result.get("benchmarks"):
            print(f"  Got {len(result['benchmarks'])} results!")
            for b in result["benchmarks"]:
                print(f"    {b.get('name', '?')} (id={b.get('id', '?')})")
