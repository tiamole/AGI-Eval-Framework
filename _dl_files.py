"""List files in each version and download run.json files."""
import os
import json
import requests as req_lib

os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import (
    ApiDownloadKernelOutputRequest,
    ApiListKernelFilesRequest,
    ApiGetKernelRequest,
)

api = KaggleApi()
api.authenticate()

with api.build_kaggle_client() as kaggle:
    kac = kaggle.kernels.kernels_api_client
    
    # First, get kernel metadata to determine version count
    print("=== Getting kernel metadata ===")
    greq = ApiGetKernelRequest()
    greq.user_name = "taiwofeyijimi"
    greq.kernel_slug = "cognex-5-benchmark"
    kernel_info = kac.get_kernel(greq)
    
    meta = json.loads(str(kernel_info.metadata)) if isinstance(kernel_info.metadata, str) else kernel_info.metadata
    if isinstance(meta, dict):
        print(f"  currentVersionNumber: {meta.get('currentVersionNumber', '?')}")
        print(f"  lastRunTime: {meta.get('lastRunTime', '?')}")
    else:
        # Try as object
        for a in ['current_version_number', 'currentVersionNumber', 'version_number']:
            if hasattr(meta, a):
                print(f"  {a}: {getattr(meta, a)}")
    
    # Check ApiListKernelFilesRequest
    print("\n=== ApiListKernelFilesRequest fields ===")
    lreq = ApiListKernelFilesRequest()
    for attr in sorted(dir(lreq)):
        if not attr.startswith("_") and not callable(getattr(lreq, attr)):
            print(f"  {attr}: {getattr(lreq, attr)}")

    # List files for the kernel
    print("\n=== Listing kernel files ===")
    try:
        lreq = ApiListKernelFilesRequest()
        lreq.user_name = "taiwofeyijimi"
        lreq.kernel_slug = "cognex-5-benchmark"
        result = kac.list_kernel_files(lreq)
        print(f"  Result type: {type(result).__name__}")
        for attr in sorted(dir(result)):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None and not callable(val):
                    val_str = str(val)
                    if len(val_str) > 3000:
                        val_str = val_str[:3000] + "..."
                    print(f"  {attr}: {val_str}")
    except Exception as e:
        print(f"  Error: {e}")

    # Try to download specific output files for each version
    # We know from the latest output that .run.json files follow the pattern:
    # cognex5_leaderboard-run_id_Run_1_google_gemini-2.0-flash.run.json
    # Let's try downloading known files
    known_files = [
        "analysis_output/leaderboard_report.json",
        "cognex5_leaderboard.task.json",
    ]
    
    for version in [1, 2]:
        print(f"\n\n=== Version {version} ===")
        for fpath in known_files:
            print(f"\n  Downloading: {fpath}")
            try:
                dlreq = ApiDownloadKernelOutputRequest()
                dlreq.owner_slug = "taiwofeyijimi"
                dlreq.kernel_slug = "cognex-5-benchmark"
                dlreq.version_number = version
                dlreq.file_path = fpath
                
                result = kac.download_kernel_output(dlreq)
                print(f"    Result type: {type(result).__name__}")
                
                # HttpRedirect has a url
                if hasattr(result, 'url') and result.url:
                    print(f"    Redirect URL: {result.url[:200]}...")
                    # Follow the redirect and download
                    resp = req_lib.get(result.url, stream=True)
                    if resp.status_code == 200:
                        out_dir = f"kaggle_output_benchmark/v{version}"
                        os.makedirs(os.path.dirname(os.path.join(out_dir, fpath)), exist_ok=True)
                        out_path = os.path.join(out_dir, fpath)
                        with open(out_path, "wb") as f:
                            f.write(resp.content)
                        print(f"    Saved: {out_path} ({len(resp.content)} bytes)")
                        
                        # If it's a json, print summary
                        if fpath.endswith(".json"):
                            try:
                                data = json.loads(resp.content)
                                if isinstance(data, dict):
                                    print(f"    Keys: {list(data.keys())[:10]}")
                            except:
                                pass
                    else:
                        print(f"    Download failed: {resp.status_code}")
                        
                for attr in sorted(dir(result)):
                    if not attr.startswith("_") and attr not in ["url"]:
                        val = getattr(result, attr)
                        if val is not None and not callable(val):
                            print(f"    {attr}: {str(val)[:200]}")
            except Exception as e:
                err = str(e)[:300]
                print(f"    Error: {err}")
