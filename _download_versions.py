"""Download all benchmark notebook version outputs from Kaggle."""
import json
import urllib.request
import os
import sys
import zipfile
import io

TOKEN = os.environ.get("KAGGLE_API_TOKEN", "KGAT_61391708ae63a9e6c10fe6776f440c8c")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
KERNEL = "taiwofeyijimi/cognex-5-benchmark"
BASE = "https://www.kaggle.com/api/v1"

def api_get(path, raw=False):
    url = f"{BASE}/{path}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        resp = urllib.request.urlopen(req)
        if raw:
            return resp.read()
        return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:500]
        print(f"  HTTP {e.code}: {body}")
        return None

# Step 1: Get kernel metadata
print("=== Kernel metadata ===")
meta = api_get(f"kernels/{KERNEL}")
if meta:
    for k in ["id", "title", "currentRunningVersion", "totalVotes", "totalViews", "lastRunTime"]:
        print(f"  {k}: {meta.get(k)}")
    total_versions = meta.get("currentRunningVersion", 0)
    print(f"\nTotal versions: {total_versions}")
else:
    print("Could not get kernel metadata, trying list API...")
    data = api_get(f"kernels/list?search=cognex-5-benchmark&user=taiwofeyijimi")
    if data:
        for k in data:
            print(json.dumps(k, indent=2)[:1000])
    sys.exit(1)

# Step 2: Try to pull kernel output for each version
# The standard endpoint is: kernels/output with userName and kernelSlug
owner, slug = KERNEL.split("/")

print("\n=== Trying different API endpoints ===")

# Try the documented kaggle API endpoints
endpoints_to_try = [
    f"kernels/output?userName={owner}&kernelSlug={slug}",
    f"kernels/{owner}/{slug}/output",
]

for ep in endpoints_to_try:
    print(f"\nTrying: {ep}")
    result = api_get(ep)
    if result:
        print(f"  Success! Keys: {list(result.keys()) if isinstance(result, dict) else type(result)}")
        if isinstance(result, dict):
            print(json.dumps(result, indent=2)[:2000])
        break

# Step 3: Try downloading raw output (zip) for each version
print("\n=== Attempting raw output download per version ===")
out_base = "kaggle_output_versions"
os.makedirs(out_base, exist_ok=True)

for v in range(1, total_versions + 1):
    print(f"\n--- Version {v} ---")
    out_dir = os.path.join(out_base, f"v{v}")
    os.makedirs(out_dir, exist_ok=True)
    
    # Try multiple URL patterns
    patterns = [
        f"kernels/output?userName={owner}&kernelSlug={slug}&version={v}",
        f"kernels/{owner}/{slug}/output?version={v}",
    ]
    
    for pattern in patterns:
        print(f"  Trying: {pattern}")
        try:
            url = f"{BASE}/{pattern}"
            req = urllib.request.Request(url, headers=HEADERS)
            resp = urllib.request.urlopen(req)
            content_type = resp.headers.get("Content-Type", "")
            data = resp.read()
            print(f"  Got response: {len(data)} bytes, Content-Type: {content_type}")
            
            if "zip" in content_type or data[:4] == b"PK\x03\x04":
                # It's a zip file
                with zipfile.ZipFile(io.BytesIO(data)) as zf:
                    names = zf.namelist()
                    print(f"  Zip contains {len(names)} files")
                    for name in names:
                        if ".run.json" in name or "leaderboard_report" in name:
                            print(f"    Extracting: {name}")
                            zf.extract(name, out_dir)
                    # Extract all
                    zf.extractall(out_dir)
                print(f"  Extracted to {out_dir}")
                break
            else:
                # JSON response
                try:
                    jdata = json.loads(data)
                    print(f"  JSON response: {json.dumps(jdata, indent=2)[:500]}")
                    # Check if it has file list
                    if isinstance(jdata, dict) and "files" in jdata:
                        for f in jdata["files"]:
                            print(f"    File: {f.get('fileName', f.get('name', '?'))}")
                except:
                    print(f"  Raw: {data[:200]}")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")[:200]
            print(f"  HTTP {e.code}: {body}")
        except Exception as e:
            print(f"  Error: {e}")

# Step 4: Try the Kaggle API Python client if available
print("\n=== Checking for kaggle Python package ===")
try:
    from kaggle.api.kaggle_api_extended import KaggleApi
    api = KaggleApi()
    api.authenticate()
    
    # Try kernel_output with version
    for v in range(1, total_versions + 1):
        out_dir = os.path.join(out_base, f"v{v}")
        os.makedirs(out_dir, exist_ok=True)
        print(f"\nVersion {v}: Trying KaggleApi.kernel_output()")
        try:
            result = api.kernel_output(owner, slug, path=out_dir)
            print(f"  Result: {result}")
        except Exception as e:
            print(f"  Error: {e}")
except ImportError:
    print("  kaggle package not installed as Python library")
except Exception as e:
    print(f"  Error with kaggle API: {e}")

print("\n=== Done ===")
