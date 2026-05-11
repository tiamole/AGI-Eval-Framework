"""Map scriptVersionId=311143315 to a version number and download its output."""
import os, json, requests

os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import (
    ApiDownloadKernelOutputRequest,
    ApiGetKernelRequest,
)

api = KaggleApi()
api.authenticate()

OWNER = "taiwofeyijimi"
KERNEL = "cognex-5-benchmark"

with api.build_kaggle_client() as kaggle:
    kac = kaggle.kernels.kernels_api_client

    # 1. Get kernel info to check version metadata
    print("=== Kernel metadata ===")
    greq = ApiGetKernelRequest()
    greq.user_name = OWNER
    greq.kernel_slug = KERNEL
    result = kac.get_kernel(greq)
    
    # Check metadata for version info
    meta = result.metadata
    if isinstance(meta, str):
        meta = json.loads(meta)
    if isinstance(meta, dict):
        for k in sorted(meta.keys()):
            v = meta[k]
            if isinstance(v, (str, int, float, bool)):
                print(f"  {k}: {v}")
    
    # 2. Try to list sessions
    print("\n=== Listing kernel sessions ===")
    try:
        sreq = ApiListKernelSessionsRequest()
        sreq.user_name = OWNER
        sreq.kernel_slug = KERNEL
        sessions = kac.list_kernel_sessions(sreq)
        print(f"  Result type: {type(sessions).__name__}")
        for attr in ['sessions', 'items', 'entries', 'results']:
            if hasattr(sessions, attr):
                items = getattr(sessions, attr)
                print(f"  {attr}: {len(items) if items else 0}")
                if items:
                    for i, s in enumerate(items[:10]):
                        print(f"    [{i}] {s}")
    except Exception as ex:
        print(f"  ERROR: {ex}")
    
    # 3. Try web scrape with auth
    print("\n=== Web page check ===")
    token = os.environ["KAGGLE_API_TOKEN"]
    headers = {"Authorization": f"Bearer {token}"}
    
    # Try the pagedata endpoint
    urls_to_try = [
        f"https://www.kaggle.com/api/i/kernels.KernelsService/GetKernelSessionOutputs?scriptVersionId=311143315",
        f"https://www.kaggle.com/api/i/kernels.KernelsService/GetScriptVersion?scriptVersionId=311143315",
    ]
    
    for url in urls_to_try:
        try:
            resp = requests.post(url, headers=headers, json={})
            print(f"  POST {url.split('/')[-1]}: {resp.status_code}")
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    print(f"    Data: {json.dumps(data, indent=2)[:500]}")
                except:
                    print(f"    Text: {resp.text[:300]}")
        except Exception as ex:
            print(f"  ERROR: {ex}")

    # 4. Try internal Kaggle API to get version info
    print("\n=== Internal API attempts ===")
    internal_urls = [
        ("GetKernel with scriptVersionId", 
         "https://www.kaggle.com/api/i/kernels.KernelsService/GetKernel",
         {"scriptVersionId": 311143315}),
        ("GetKernel with scriptVersionId str", 
         "https://www.kaggle.com/api/i/kernels.KernelsService/GetKernel",
         {"scriptVersionId": "311143315"}),
        ("ListKernelVersions",
         "https://www.kaggle.com/api/i/kernels.KernelsService/ListKernelVersions",
         {"userName": OWNER, "kernelSlug": KERNEL, "pageSize": 20}),
    ]
    
    for name, url, payload in internal_urls:
        try:
            resp = requests.post(url, headers=headers, json=payload)
            print(f"\n  {name}: {resp.status_code}")
            if resp.status_code == 200:
                try:
                    data = resp.json()
                    text = json.dumps(data, indent=2)
                    print(f"    {text[:1000]}")
                except:
                    print(f"    {resp.text[:500]}")
            elif resp.status_code in (400, 403):
                print(f"    {resp.text[:200]}")
        except Exception as ex:
            print(f"  ERROR: {ex}")
