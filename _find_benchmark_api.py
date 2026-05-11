"""Find benchmark leaderboard methods in kaggle API."""
from kaggle.api.kaggle_api_extended import KaggleApi
import inspect

# Find benchmark-related methods
print("=== Benchmark-related methods ===")
for name in sorted(dir(KaggleApi)):
    if "benchmark" in name.lower() or "leaderboard" in name.lower():
        print(f"  {name}")

# Look for get_benchmark_leaderboard
for name in sorted(dir(KaggleApi)):
    if "benchmark" in name.lower():
        try:
            src = inspect.getsource(getattr(KaggleApi, name))
            print(f"\n{'='*60}")
            print(f"=== {name} ===")
            print(src[:5000])
        except (TypeError, OSError):
            pass

# Also check build_kaggle_client and what services are available
print("\n\n=== Available in kaggle client ===")
api = KaggleApi()
api.authenticate()

# Check API client for benchmark services
try:
    with api.build_kaggle_client() as kaggle:
        for attr in sorted(dir(kaggle)):
            if not attr.startswith("_"):
                print(f"  {attr}: {type(getattr(kaggle, attr)).__name__}")
except Exception as e:
    print(f"  Error: {e}")

# Check ApiListKernelSessionOutputRequest for version fields
print("\n\n=== ApiListKernelSessionOutputRequest fields ===")
try:
    from kaggle.api_client import ApiListKernelSessionOutputRequest
    for attr in sorted(dir(ApiListKernelSessionOutputRequest)):
        if not attr.startswith("_"):
            print(f"  {attr}")
except ImportError:
    # Try different import paths
    import kaggle
    for mod_name in dir(kaggle):
        if "request" in mod_name.lower() or "kernel" in mod_name.lower():
            print(f"  kaggle.{mod_name}")
