"""Download kernel output using download_kernel_output_zip with scriptVersionId."""
import os
import json

os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import (
    ApiDownloadKernelOutputRequest,
    ApiDownloadKernelOutputZipRequest,
)

# Check fields on these request types
print("=== ApiDownloadKernelOutputRequest ===")
req1 = ApiDownloadKernelOutputRequest()
for attr in sorted(dir(req1)):
    if not attr.startswith("_") and not callable(getattr(req1, attr)):
        print(f"  {attr}: {type(getattr(req1, attr)).__name__} = {getattr(req1, attr)}")

print(f"  endpoint: {req1.endpoint()}")
print(f"  method: {req1.method()}")

print("\n=== ApiDownloadKernelOutputZipRequest ===")
req2 = ApiDownloadKernelOutputZipRequest()
for attr in sorted(dir(req2)):
    if not attr.startswith("_") and not callable(getattr(req2, attr)):
        print(f"  {attr}: {type(getattr(req2, attr)).__name__} = {getattr(req2, attr)}")

print(f"  endpoint: {req2.endpoint()}")
print(f"  method: {req2.method()}")

# Now try to download
api = KaggleApi()
api.authenticate()

VERSION_ID = 311143315
OUT_DIR = f"kaggle_output_benchmark/v_{VERSION_ID}"
os.makedirs(OUT_DIR, exist_ok=True)

with api.build_kaggle_client() as kaggle:
    kac = kaggle.kernels.kernels_api_client
    
    # Try download_kernel_output_zip
    print("\n=== Trying download_kernel_output_zip ===")
    try:
        req = ApiDownloadKernelOutputZipRequest()
        req.user_name = "taiwofeyijimi"
        req.kernel_slug = "cognex-5-benchmark"
        
        # Check if we can set version
        if hasattr(req, 'script_version_id'):
            req.script_version_id = VERSION_ID
            print(f"  Set script_version_id to {VERSION_ID}")
        elif hasattr(req, 'version_number'):
            print("  Has version_number field")
        
        # Print what we're sending
        body = ApiDownloadKernelOutputZipRequest.to_dict(req)
        print(f"  Request: {json.dumps(body)}")
        
        result = kac.download_kernel_output_zip(req)
        print(f"  Result type: {type(result).__name__}")
        
        # FileDownload - save it
        if hasattr(result, 'content'):
            outpath = os.path.join(OUT_DIR, "output.zip")
            with open(outpath, "wb") as f:
                f.write(result.content)
            print(f"  Saved to {outpath} ({len(result.content)} bytes)")
        elif hasattr(result, 'prepare_from'):
            print(f"  Attrs: {[a for a in dir(result) if not a.startswith('_')]}")
        else:
            print(f"  Attrs: {[a for a in dir(result) if not a.startswith('_')]}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Try download_kernel_output (redirect)
    print("\n=== Trying download_kernel_output ===")
    try:
        req = ApiDownloadKernelOutputRequest()
        req.user_name = "taiwofeyijimi"
        req.kernel_slug = "cognex-5-benchmark"
        
        if hasattr(req, 'file_name'):
            # Try downloading specific files
            req.file_name = "cognex5_leaderboard.task.json"
            print(f"  Requesting file: {req.file_name}")
        
        body = ApiDownloadKernelOutputRequest.to_dict(req)
        print(f"  Request: {json.dumps(body)}")
        
        result = kac.download_kernel_output(req)
        print(f"  Result type: {type(result).__name__}")
        print(f"  Attrs: {[a for a in dir(result) if not a.startswith('_')]}")
        
        if hasattr(result, 'url'):
            print(f"  Redirect URL: {result.url}")
        if hasattr(result, 'location'):
            print(f"  Location: {result.location}")
    except Exception as e:
        print(f"  Error: {e}")
