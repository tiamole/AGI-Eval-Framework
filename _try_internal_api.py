"""Try internal Kaggle APIs to get versioned kernel outputs."""
import json
import urllib.request
import os

TOKEN = os.environ.get("KAGGLE_API_TOKEN", "KGAT_61391708ae63a9e6c10fe6776f440c8c")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
BASE = "https://www.kaggle.com"
KERNEL_ID = 115169680  # from kernel-metadata.json

def try_get(url, label=""):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        resp = urllib.request.urlopen(req)
        ct = resp.headers.get("Content-Type", "")
        data = resp.read()
        if len(data) > 10000:
            print(f"  OK: {len(data)} bytes ({ct})")
            return data
        try:
            jdata = json.loads(data)
            print(f"  OK: {json.dumps(jdata, indent=2, ensure_ascii=False)[:2000]}")
            return jdata
        except:
            print(f"  OK: {data[:500]}")
            return data
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        if "<html" in body.lower() or "<!doctype" in body.lower():
            body = "(HTML page)"
        print(f"  HTTP {e.code}: {body}")
        return None

# First, try to get kernel versions list
print("=== Getting kernel version info ===")
version_urls = [
    f"{BASE}/api/v1/kernels/list?user=taiwofeyijimi&search=cognex-5-benchmark",
    f"{BASE}/api/i/kernels.KernelsService/GetKernel?id={KERNEL_ID}",
    f"{BASE}/api/i/kernels.KernelsService/GetKernelVersions?kernelId={KERNEL_ID}",
    f"{BASE}/api/i/kernels.KernelsService/ListKernelVersions?kernelId={KERNEL_ID}",
]

for url in version_urls:
    print(f"\n{url}")
    try_get(url)

# Try kernel output with version via REST API with kernel ID  
print("\n\n=== Trying kernel output with kernel ID ===")
output_urls = [
    f"{BASE}/api/v1/kernels/{KERNEL_ID}/output",
    f"{BASE}/api/v1/kernels/output/{KERNEL_ID}",
]
for url in output_urls:
    print(f"\n{url}")
    try_get(url)

# Try the kaggle internal API for kernel output with different params
print("\n\n=== Trying internal APIs for kernel output ===")
internal_urls = [
    f"{BASE}/api/i/kernels.KernelsService/GetKernelOutput?kernelId={KERNEL_ID}",
    f"{BASE}/api/i/kernels.KernelsService/GetKernelOutput?kernelId={KERNEL_ID}&versionNumber=1",
    f"{BASE}/api/i/kernels.KernelsService/GetKernelOutput?kernelId={KERNEL_ID}&versionNumber=5",
]
for url in internal_urls:
    print(f"\n{url}")
    try_get(url)

# Try the benchmark run endpoints directly
print("\n\n=== Trying benchmark run APIs ===")
benchmark_urls = [
    f"{BASE}/api/i/benchmarks.BenchmarkVersionService/ListBenchmarkTaskRuns?ownerSlug=taiwofeyijimi&benchmarkSlug=cognex5-leaderboard",
    f"{BASE}/api/i/benchmarks.BenchmarkTaskRunService/ListBenchmarkTaskRuns?ownerSlug=taiwofeyijimi&benchmarkSlug=cognex5-leaderboard",
    f"{BASE}/api/v1/benchmarks/taiwofeyijimi/cognex5-leaderboard/runs",
    f"{BASE}/api/v1/benchmarks/taiwofeyijimi/cognex5-leaderboard/versions",
]
for url in benchmark_urls:
    print(f"\n{url}")
    try_get(url)

# Try a direct approach: download output as zip
print("\n\n=== Trying direct zip download of kernel output ===")
zip_urls = [
    f"{BASE}/kernels/output/taiwofeyijimi/cognex-5-benchmark",
    f"{BASE}/code/taiwofeyijimi/cognex-5-benchmark/output",
]
for url in zip_urls:
    print(f"\n{url}")
    try_get(url)
