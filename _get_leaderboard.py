"""Use the Kaggle Benchmarks Python API to get leaderboard and runs."""
import os
import json
os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
import inspect

api = KaggleApi()
api.authenticate()

# Import the request types
from kagglesdk.benchmarks.types.benchmark_tasks_api_service import (
    ApiListBenchmarkTaskRunsRequest,
    ApiDownloadBenchmarkTaskRunOutputRequest,
    ApiGetBenchmarkTaskRequest,
    ApiListBenchmarkTasksRequest,
)
from kagglesdk.benchmarks.types.benchmarks_api_service import (
    ApiGetBenchmarkLeaderboardRequest,
    ApiListBenchmarkModelsRequest,
)

# Inspect request type fields
print("=== ApiGetBenchmarkLeaderboardRequest fields ===")
req = ApiGetBenchmarkLeaderboardRequest()
for attr in sorted(dir(req)):
    if not attr.startswith("_"):
        print(f"  {attr}")

print("\n=== ApiListBenchmarkTaskRunsRequest fields ===")
req2 = ApiListBenchmarkTaskRunsRequest()
for attr in sorted(dir(req2)):
    if not attr.startswith("_"):
        print(f"  {attr}")

print("\n=== ApiDownloadBenchmarkTaskRunOutputRequest fields ===")
req3 = ApiDownloadBenchmarkTaskRunOutputRequest()
for attr in sorted(dir(req3)):
    if not attr.startswith("_"):
        print(f"  {attr}")

print("\n=== ApiGetBenchmarkTaskRequest fields ===")
req4 = ApiGetBenchmarkTaskRequest()
for attr in sorted(dir(req4)):
    if not attr.startswith("_"):
        print(f"  {attr}")

print("\n=== ApiListBenchmarkModelsRequest fields ===")
req5 = ApiListBenchmarkModelsRequest()
for attr in sorted(dir(req5)):
    if not attr.startswith("_"):
        print(f"  {attr}")

# Now try to call the APIs
with api.build_kaggle_client() as kaggle:
    bm = kaggle.benchmarks
    
    # Try to get the leaderboard
    print("\n\n=== Getting benchmark leaderboard ===")
    try:
        req = ApiGetBenchmarkLeaderboardRequest()
        req.owner_slug = "taiwofeyijimi"
        req.benchmark_slug = "cognex5-leaderboard"
        result = bm.benchmarks_api_client.get_benchmark_leaderboard(req)
        print(f"Result type: {type(result).__name__}")
        for attr in dir(result):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None:
                    print(f"  {attr}: {str(val)[:500]}")
    except Exception as e:
        print(f"  Error: {e}")

    # Try listing benchmark tasks
    print("\n\n=== Listing benchmark tasks ===")
    try:
        req = ApiListBenchmarkTasksRequest()
        req.owner_slug = "taiwofeyijimi"
        result = bm.benchmark_tasks_api_client.list_benchmark_tasks(req)
        print(f"Result type: {type(result).__name__}")
        for attr in dir(result):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None:
                    print(f"  {attr}: {str(val)[:2000]}")
    except Exception as e:
        print(f"  Error: {e}")

    # Try listing task runs
    print("\n\n=== Listing benchmark task runs ===")
    try:
        req = ApiListBenchmarkTaskRunsRequest()
        req.owner_slug = "taiwofeyijimi"
        req.benchmark_slug = "cognex5-leaderboard"
        result = bm.benchmark_tasks_api_client.list_benchmark_task_runs(req)
        print(f"Result type: {type(result).__name__}")
        for attr in dir(result):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None:
                    print(f"  {attr}: {str(val)[:2000]}")
    except Exception as e:
        print(f"  Error: {e}")
