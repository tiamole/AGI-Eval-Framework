"""Figure out ApiBenchmarkTaskSlug and get task runs."""
import os
import json
os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
import inspect

# Find the ApiBenchmarkTaskSlug type
from kagglesdk.benchmarks.types.benchmark_tasks_api_service import (
    ApiListBenchmarkTaskRunsRequest,
    ApiDownloadBenchmarkTaskRunOutputRequest,
    ApiGetBenchmarkTaskRequest,
)

# Search for it
import kagglesdk.benchmarks.types
print("=== Looking for ApiBenchmarkTaskSlug ===")
for mod_name in dir(kagglesdk.benchmarks.types):
    mod = getattr(kagglesdk.benchmarks.types, mod_name)
    if hasattr(mod, "ApiBenchmarkTaskSlug"):
        print(f"Found in: kagglesdk.benchmarks.types.{mod_name}")
        slug_cls = getattr(mod, "ApiBenchmarkTaskSlug")
        print(f"Type: {type(slug_cls)}")
        print(f"Dir: {[a for a in dir(slug_cls) if not a.startswith('_')]}")
        
        # Create instance
        s = slug_cls()
        for attr in dir(s):
            if not attr.startswith("_"):
                print(f"  {attr}: {type(getattr(s, attr)).__name__}")
        break
else:
    # Broader search
    import kagglesdk
    for pkg_name in dir(kagglesdk):
        pkg = getattr(kagglesdk, pkg_name)
        if hasattr(pkg, "types"):
            types_mod = getattr(pkg, "types")
            for sub in dir(types_mod):
                sub_mod = getattr(types_mod, sub)
                if hasattr(sub_mod, "ApiBenchmarkTaskSlug"):
                    print(f"  Found in kagglesdk.{pkg_name}.types.{sub}")
                    slug_cls = getattr(sub_mod, "ApiBenchmarkTaskSlug")
                    s = slug_cls()
                    for attr in dir(s):
                        if not attr.startswith("_"):
                            print(f"    {attr}: {type(getattr(s, attr)).__name__}")
                    break

# Also check imports in the module
import kagglesdk.benchmarks.types.benchmark_tasks_api_service as btas
print("\n=== All exports from benchmark_tasks_api_service ===")
for name in sorted(dir(btas)):
    if name.startswith("Api"):
        print(f"  {name}")

# Try a broader module search
print("\n=== Searching all kagglesdk submodules ===")
import pkgutil
import importlib

def search_attr(module, target_name, prefix=""):
    for attr in dir(module):
        if target_name.lower() in attr.lower():
            print(f"  {prefix}.{attr}")

search_attr(kagglesdk, "BenchmarkTaskSlug", "kagglesdk")

# Check benchmark_task_run module
try:
    from kagglesdk.benchmarks.types import benchmark_task_run
    print("\n=== benchmark_task_run ===")
    for name in dir(benchmark_task_run):
        if not name.startswith("_"):
            print(f"  {name}")
except ImportError:
    pass

# Try importing directly
try:
    from kagglesdk.benchmarks.types.benchmark_tasks_api_service import ApiBenchmarkTaskSlug
    print("\n=== ApiBenchmarkTaskSlug (direct import) ===")
    s = ApiBenchmarkTaskSlug()
    for attr in dir(s):
        if not attr.startswith("_"):
            print(f"  {attr}: {type(getattr(s, attr)).__name__}")
except ImportError as e:
    print(f"  Cannot import: {e}")

# List all .py files in the benchmarks types directory
import pathlib
types_dir = pathlib.Path(kagglesdk.benchmarks.types.__file__).parent
print(f"\n=== Files in {types_dir} ===")
for f in sorted(types_dir.glob("*.py")):
    print(f"  {f.name}")
