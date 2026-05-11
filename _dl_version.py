"""Download kernel output for a specific scriptVersionId."""
import os
import json

os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import ApiListKernelSessionOutputRequest

api = KaggleApi()
api.authenticate()

VERSION_ID = 311143315
OUT_DIR = f"kaggle_output_benchmark/v_{VERSION_ID}"
os.makedirs(OUT_DIR, exist_ok=True)

with api.build_kaggle_client() as kaggle:
    kac = kaggle.kernels.kernels_api_client
    
    # Check available methods
    import inspect
    for name in sorted(dir(kac)):
        if not name.startswith("_") and callable(getattr(kac, name)):
            try:
                sig = inspect.signature(getattr(kac, name))
                print(f"  {name}{sig}")
            except:
                print(f"  {name}()")
    
    # The standard method uses ApiListKernelSessionOutputRequest
    # which has: user_name, kernel_slug, page_size, page_token
    # No version field. But the web URL uses scriptVersionId.
    
    # Let's check if we can monkey-patch or find another endpoint
    req = ApiListKernelSessionOutputRequest()
    req.user_name = "taiwofeyijimi"
    req.kernel_slug = "cognex-5-benchmark"
    
    # Check the serialized form
    body = ApiListKernelSessionOutputRequest.to_dict(req)
    print(f"\nDefault request body: {json.dumps(body)}")
    
    # Check endpoint
    print(f"Endpoint: {req.endpoint()}")
    print(f"Method: {req.method()}")
