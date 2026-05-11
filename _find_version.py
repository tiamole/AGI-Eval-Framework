"""Try to get version info for scriptVersionId=311143315 using various approaches."""
import os, json, requests

token = "KGAT_61391708ae63a9e6c10fe6776f440c8c"
headers = {"Authorization": f"Bearer {token}"}

OWNER = "taiwofeyijimi"
KERNEL = "cognex-5-benchmark"
SVID = 311143315

# Approach 1: REST v1 endpoints with various params
print("=== REST API v1 ===")
rest_urls = [
    f"https://www.kaggle.com/api/v1/kernels/{OWNER}/{KERNEL}",
    f"https://www.kaggle.com/api/v1/kernels/status/{OWNER}/{KERNEL}",
]
for url in rest_urls:
    resp = requests.get(url, headers=headers)
    print(f"\n  GET {url.split('v1/')[-1]}: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        # Look for version info
        for k in sorted(data.keys()):
            print(f"    {k}: {str(data[k])[:200]}")

# Approach 2: Internal API - try different service calls
print("\n\n=== Internal API ===")
internals = [
    ("GetKernel by userName+slug",
     "https://www.kaggle.com/api/i/kernels.KernelsService/GetKernel",
     {"userName": OWNER, "kernelSlug": KERNEL}),
    ("GetKernelVersions",
     "https://www.kaggle.com/api/i/kernels.KernelsService/GetKernelVersions",
     {"userName": OWNER, "kernelSlug": KERNEL}),
    ("ListVersions",
     "https://www.kaggle.com/api/i/kernels.KernelsService/ListVersions",
     {"userName": OWNER, "kernelSlug": KERNEL}),
    ("GetScriptVersion by id",
     "https://www.kaggle.com/api/i/kernels.KernelsService/GetScriptVersion",
     {"id": SVID}),
    ("GetKernelSession",
     "https://www.kaggle.com/api/i/kernels.KernelsService/GetKernelSession",
     {"id": SVID}),
    ("GetKernelSession sessionId",
     "https://www.kaggle.com/api/i/kernels.KernelsService/GetKernelSession",
     {"sessionId": SVID}),
    ("GetKernelSessionOutput",
     "https://www.kaggle.com/api/i/kernels.KernelsService/GetKernelSessionOutput",
     {"kernelSessionId": SVID}),
    ("ListKernelOutputFiles",
     "https://www.kaggle.com/api/i/kernels.KernelsService/ListKernelOutputFiles",
     {"kernelSessionId": SVID}),
    ("GetScriptVersionByNumber",
     "https://www.kaggle.com/api/i/kernels.KernelsService/GetScriptVersionByNumber",
     {"userName": OWNER, "kernelSlug": KERNEL, "versionNumber": 5}),
]

for name, url, payload in internals:
    try:
        resp = requests.post(url, headers=headers, json=payload)
        print(f"\n  {name}: {resp.status_code}")
        if resp.status_code == 200:
            text = resp.text[:2000]
            print(f"    {text}")
        elif resp.status_code in (400, 403, 404):
            print(f"    {resp.text[:200]}")
    except Exception as ex:
        print(f"    ERROR: {ex}")

# Approach 3: Get the page meta via embed/api URLs
print("\n\n=== Page-level APIs ===")
page_urls = [
    f"https://www.kaggle.com/kernels/scriptcontent/{SVID}",
    f"https://www.kaggle.com/kernels/output/{SVID}",
]
for url in page_urls:
    resp = requests.get(url, headers=headers, allow_redirects=False)
    print(f"\n  GET {url}: {resp.status_code}")
    if resp.status_code in (301, 302):
        print(f"    Location: {resp.headers.get('Location', '?')}")
    elif resp.status_code == 200:
        ct = resp.headers.get('content-type', '')
        print(f"    Content-Type: {ct}")
        if 'json' in ct:
            print(f"    {resp.text[:500]}")
        elif 'zip' in ct or 'octet' in ct:
            print(f"    Binary data: {len(resp.content)} bytes")
        else:
            print(f"    {resp.text[:300]}")
