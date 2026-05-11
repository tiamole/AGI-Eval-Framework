"""Try using the Python kaggle API directly to get kernel output with pagination."""
import os
import json
os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi

api = KaggleApi()
api.authenticate()

# Try the kernels_output with full response to check pagination
print("=== Kernel output with full return ===")
result = api.kernels_output("taiwofeyijimi/cognex-5-benchmark", path="kaggle_output_benchmark/check", force=True, quiet=False)
outfiles, token = result
print(f"Files: {len(outfiles)}")
print(f"Token: {token}")

if token:
    print(f"\nNext page token exists: {token[:100]}")

# Check what methods are available for kernels
print("\n=== Kernel-related methods ===")
for name in sorted(dir(api)):
    if "kernel" in name.lower():
        print(f"  {name}")

# Try kernels_list_files  
print("\n=== Kernel files ===")
try:
    result = api.kernels_list_files("taiwofeyijimi/cognex-5-benchmark")
    print(f"Result type: {type(result)}")
    if isinstance(result, dict):
        print(json.dumps(result, indent=2)[:3000])
    elif isinstance(result, list):
        for item in result[:10]:
            print(f"  {item}")
    else:
        print(f"  {result}")
except Exception as e:
    print(f"  Error: {e}")

# Try kernels_status
print("\n=== Kernel status ===")
try:
    result = api.kernels_status("taiwofeyijimi/cognex-5-benchmark")
    print(f"Result: {result}")
except Exception as e:
    print(f"  Error: {e}")

# Check build_kaggle_client for kernel session APIs
print("\n=== Internal kernel session APIs ===")
with api.build_kaggle_client() as kaggle:
    kernels = kaggle.kernels
    print(f"Kernels service type: {type(kernels).__name__}")
    
    # List available methods/attrs
    for attr in sorted(dir(kernels)):
        if not attr.startswith("_"):
            obj = getattr(kernels, attr)
            print(f"  {attr}: {type(obj).__name__}")
    
    # Check kernels_api_client methods
    kac = kernels.kernels_api_client
    print(f"\nKernelsApiClient methods:")
    import inspect
    for name in sorted(dir(kac)):
        if not name.startswith("_"):
            m = getattr(kac, name)
            if callable(m):
                try:
                    sig = inspect.signature(m)
                    print(f"  {name}{sig}")
                except:
                    print(f"  {name}()")
