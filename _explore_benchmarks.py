"""Explore the Kaggle Benchmarks API service."""
import os
os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
import inspect

api = KaggleApi()
api.authenticate()

with api.build_kaggle_client() as kaggle:
    benchmarks = kaggle.benchmarks
    print("=== Benchmarks service methods ===")
    for attr in sorted(dir(benchmarks)):
        if not attr.startswith("_"):
            obj = getattr(benchmarks, attr)
            print(f"  {attr}: {type(obj).__name__}")
    
    # Check benchmark_api_client
    print("\n=== Benchmarks API client ===")
    bac = benchmarks.benchmark_api_client if hasattr(benchmarks, 'benchmark_api_client') else None
    if bac:
        for attr in sorted(dir(bac)):
            if not attr.startswith("_"):
                print(f"  {attr}: {type(getattr(bac, attr)).__name__}")
    
    # Try to find all available sub-clients
    for attr in dir(benchmarks):
        if "client" in attr.lower() or "api" in attr.lower():
            obj = getattr(benchmarks, attr)
            print(f"\n=== benchmarks.{attr} ===")
            for method in sorted(dir(obj)):
                if not method.startswith("_"):
                    m = getattr(obj, method)
                    if callable(m):
                        try:
                            sig = inspect.signature(m)
                            print(f"  {method}{sig}")
                        except:
                            print(f"  {method}()")

    # Try calling the leaderboard API
    print("\n\n=== Trying to get leaderboard ===")
    # Look for methods with "leaderboard" or "run" in name
    for attr in dir(benchmarks):
        if "leader" in attr.lower() or "run" in attr.lower():
            print(f"  Found: benchmarks.{attr}")
    
    # Check if there are sub-objects
    for attr in dir(benchmarks):
        obj = getattr(benchmarks, attr)
        if hasattr(obj, '__dict__') and not attr.startswith('_') and not callable(obj):
            print(f"\n=== benchmarks.{attr} ===")
            for sub in dir(obj):
                if not sub.startswith("_") and callable(getattr(obj, sub)):
                    print(f"  {sub}")
