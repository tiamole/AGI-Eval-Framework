"""Final attempt: Try ALL possible approaches to get benchmark leaderboard."""
import os
import json
import urllib.request
os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

TOKEN = os.environ["KAGGLE_API_TOKEN"]
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

# Approach 1: Try fetching the benchmark web page with auth
print("=== Approach 1: Fetch benchmark web page with auth ===")
urls_to_try = [
    "https://www.kaggle.com/benchmarks/taiwofeyijimi/cognex5-leaderboard",
    "https://www.kaggle.com/benchmarks/tasks/taiwofeyijimi/cognex5-leaderboard",
    "https://www.kaggle.com/benchmarks/tasks/taiwofeyijimi/cognex5-leaderboard?compare=true",
]
for url in urls_to_try:
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        resp = urllib.request.urlopen(req)
        html = resp.read().decode("utf-8", errors="replace")
        # Look for JSON data embedded in the page
        if "leaderboard" in html.lower() or "model" in html.lower():
            # Try to find embedded JSON data
            import re
            # Look for window.__INITIAL_STATE or similar
            patterns = [
                r'window\.__INITIAL_STATE__\s*=\s*({.*?});',
                r'window\.Kaggle\s*=\s*({.*?});',
                r'"leaderboard"\s*:\s*(\[.*?\])',
                r'"runs"\s*:\s*(\[.*?\])',
            ]
            for pat in patterns:
                m = re.search(pat, html, re.DOTALL)
                if m:
                    print(f"  Found embedded data with pattern: {pat[:50]}")
                    print(f"  Data: {m.group(1)[:500]}")
            
            # Check for specific model names
            model_words = ["gemini", "gpt", "claude", "llama", "mistral", "qwen"]
            found_models = [w for w in model_words if w in html.lower()]
            if found_models:
                print(f"  Found model references: {found_models}")
            
            # Save for inspection
            with open("_benchmark_page.html", "w", encoding="utf-8") as f:
                f.write(html)
            print(f"  Saved page ({len(html)} chars) to _benchmark_page.html")
        else:
            print(f"  Page doesn't contain leaderboard data ({len(html)} chars)")
    except urllib.error.HTTPError as e:
        print(f"  HTTP {e.code} for {url}")

# Approach 2: Try the V1 leaderboard API with different version numbers
print("\n=== Approach 2: V1 leaderboard with version numbers ===")
for v in range(1, 6):
    url = f"https://www.kaggle.com/api/v1/benchmarks/taiwofeyijimi/cognex5-leaderboard/leaderboard?versionNumber={v}"
    try:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
        resp = urllib.request.urlopen(req)
        data = json.loads(resp.read())
        print(f"  Version {v}: SUCCESS!")
        print(json.dumps(data, indent=2)[:1000])
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:200]
        if "<html" in body.lower():
            body = "(HTML)"
        print(f"  Version {v}: HTTP {e.code} - {body}")

# Approach 3: Try the internal GetBenchmark API on www.kaggle.com
print("\n=== Approach 3: GetBenchmark via internal API ===")
internal_gets = [
    "benchmarks.BenchmarkService/GetBenchmark?ownerSlug=taiwofeyijimi&slug=cognex5-leaderboard",
    "benchmarks.BenchmarkService/GetBenchmark?ownerSlug=taiwofeyijimi&benchmarkSlug=cognex5-leaderboard",
    "benchmarks.BenchmarkService/GetBenchmark?name=cognex5-leaderboard&ownerSlug=taiwofeyijimi",
]
for path in internal_gets:
    url = f"https://www.kaggle.com/api/i/{path}"
    try:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"})
        resp = urllib.request.urlopen(req)
        data = json.loads(resp.read())
        print(f"  SUCCESS for: {path[:80]}")
        print(json.dumps(data, indent=2, ensure_ascii=False)[:3000])
        break
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:200]
        if "<html" in body.lower():
            body = "(HTML)"
        print(f"  {path[:60]} -> HTTP {e.code}: {body}")

# Approach 4: Try the BenchmarkVersionService with GET on internal API
print("\n=== Approach 4: GetLeaderboard via BenchmarkVersionService (GET) ===")
leaderboard_gets = [
    "benchmarks.BenchmarkVersionService/GetLeaderboard?ownerSlug=taiwofeyijimi&benchmarkSlug=cognex5-leaderboard",
    "benchmarks.BenchmarkVersionService/GetLeaderboard?ownerSlug=taiwofeyijimi&slug=cognex5-leaderboard",
    "benchmarks.BenchmarkVersionService/GetLeaderboard?benchmarkOwnerSlug=taiwofeyijimi&benchmarkSlug=cognex5-leaderboard",
]
for path in leaderboard_gets:
    url = f"https://www.kaggle.com/api/i/{path}"
    try:
        req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}"})
        resp = urllib.request.urlopen(req)
        data = json.loads(resp.read())
        print(f"  SUCCESS!")
        print(json.dumps(data, indent=2, ensure_ascii=False)[:5000])
        with open("benchmark_leaderboard.json", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        break
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:200]
        if "<html" in body.lower():
            body = "(HTML)"
        print(f"  HTTP {e.code}: {body}")
