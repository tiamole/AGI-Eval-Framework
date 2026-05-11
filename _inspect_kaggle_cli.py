"""Inspect kaggle CLI source code for output download logic."""
from kaggle.api.kaggle_api_extended import KaggleApi
import inspect

# Find the kernels_output method
src = inspect.getsource(KaggleApi.kernels_output)
print("=== kernels_output ===")
print(src[:5000])

# Also check if there's a kernels_output_cli or similar
print("\n\n=== All kernel-related methods ===")
for name in sorted(dir(KaggleApi)):
    if "kernel" in name.lower() or "output" in name.lower():
        print(f"  {name}")

# Check the underlying API method
print("\n\n=== Looking for kernel_output_with_http_info ===")
for name in sorted(dir(KaggleApi)):
    if "output" in name.lower() and "http" in name.lower():
        print(f"  {name}")
        try:
            src = inspect.getsource(getattr(KaggleApi, name))
            print(src[:2000])
        except:
            pass
