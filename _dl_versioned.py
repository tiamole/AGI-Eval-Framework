"""Download kernel output for a specific version using the proper API."""
import os
import json
import zipfile
import io

os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import (
    ApiDownloadKernelOutputRequest,
    ApiDownloadKernelOutputZipRequest,
)

api = KaggleApi()
api.authenticate()

# Check ApiDownloadKernelOutputZipRequest fields too
print("=== ApiDownloadKernelOutputZipRequest fields ===")
req = ApiDownloadKernelOutputZipRequest()
for attr in sorted(dir(req)):
    if not attr.startswith("_") and not callable(getattr(req, attr)):
        print(f"  {attr}: {type(getattr(req, attr)).__name__} = {repr(getattr(req, attr))}")

# Check if it also has version_number
print(f"  has version_number: {hasattr(req, 'version_number')}")

with api.build_kaggle_client() as kaggle:
    kac = kaggle.kernels.kernels_api_client
    
    # First get the kernel to find version info
    from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest
    print("\n=== Getting kernel info ===")
    try:
        greq = ApiGetKernelRequest()
        greq.user_name = "taiwofeyijimi"
        greq.kernel_slug = "cognex-5-benchmark"
        kernel_info = kac.get_kernel(greq)
        print(f"  Result type: {type(kernel_info).__name__}")
        for attr in sorted(dir(kernel_info)):
            if not attr.startswith("_"):
                val = getattr(kernel_info, attr)
                if val is not None and not callable(val):
                    val_str = str(val)
                    if len(val_str) > 200:
                        val_str = val_str[:200] + "..."
                    print(f"  {attr}: {val_str}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Try downloading via download_kernel_output with version_number
    # scriptVersionId 311143315 - we need to figure out which version number this is
    # Let's try each version number (1-5)
    for version in range(1, 8):
        print(f"\n=== Trying version_number={version} ===")
        try:
            req = ApiDownloadKernelOutputRequest()
            req.owner_slug = "taiwofeyijimi" 
            req.kernel_slug = "cognex-5-benchmark"
            req.version_number = version
            req.file_path = ""  # empty = list/all?
            
            body = ApiDownloadKernelOutputRequest.to_dict(req)
            print(f"  Request: {json.dumps(body)}")
            
            result = kac.download_kernel_output(req)
            print(f"  Result type: {type(result).__name__}")
            for attr in sorted(dir(result)):
                if not attr.startswith("_"):
                    val = getattr(result, attr)
                    if val is not None and not callable(val):
                        val_str = str(val)
                        if len(val_str) > 500:
                            val_str = val_str[:500] + "..."
                        print(f"  {attr}: {val_str}")
        except Exception as e:
            err_str = str(e)
            if "404" in err_str:
                print(f"  404 - version doesn't exist")
                break
            elif "403" in err_str:
                print(f"  403 - permission denied")
            else:
                print(f"  Error: {err_str[:300]}")
    
    # Try download_kernel_output_zip
    print("\n\n=== Trying download_kernel_output_zip ===")
    try:
        req = ApiDownloadKernelOutputZipRequest()
        req.user_name = "taiwofeyijimi"
        req.kernel_slug = "cognex-5-benchmark"
        
        body = ApiDownloadKernelOutputZipRequest.to_dict(req)
        print(f"  Request: {json.dumps(body)}")
        
        result = kac.download_kernel_output_zip(req)
        print(f"  Result type: {type(result).__name__}")
        
        # Save the zip
        for attr in sorted(dir(result)):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None and not callable(val):
                    if isinstance(val, bytes):
                        print(f"  {attr}: {len(val)} bytes")
                    elif isinstance(val, str) and len(val) > 200:
                        print(f"  {attr}: {val[:200]}...")
                    else:
                        print(f"  {attr}: {val}")
    except Exception as e:
        print(f"  Error: {str(e)[:500]}")
