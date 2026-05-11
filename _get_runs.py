"""Use correct field names for Kaggle Benchmarks API."""
import os
import json
os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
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

api = KaggleApi()
api.authenticate()

with api.build_kaggle_client() as kaggle:
    bm = kaggle.benchmarks
    
    # Try listing task runs with correct task_slug
    print("=== Listing benchmark task runs ===")
    slugs_to_try = [
        "cognex5-leaderboard",
        "cognex5_leaderboard",
        "taiwofeyijimi/cognex5-leaderboard",
        "taiwofeyijimi/cognex5_leaderboard",
    ]
    
    for slug in slugs_to_try:
        print(f"\ntask_slug = '{slug}'")
        try:
            req = ApiListBenchmarkTaskRunsRequest()
            req.task_slug = slug
            req.page_size = 50
            result = bm.benchmark_tasks_api_client.list_benchmark_task_runs(req)
            print(f"  Result type: {type(result).__name__}")
            for attr in dir(result):
                if not attr.startswith("_"):
                    val = getattr(result, attr)
                    if val is not None:
                        val_str = str(val)
                        if len(val_str) > 3000:
                            val_str = val_str[:3000] + "..."
                        print(f"  {attr}: {val_str}")
        except Exception as e:
            print(f"  Error: {e}")

    # Try getting the benchmark task
    print("\n\n=== Getting benchmark task ===")
    for slug in slugs_to_try:
        print(f"\nslug = '{slug}'")
        try:
            req = ApiGetBenchmarkTaskRequest()
            req.slug = slug
            result = bm.benchmark_tasks_api_client.get_benchmark_task(req)
            print(f"  Result type: {type(result).__name__}")
            for attr in dir(result):
                if not attr.startswith("_"):
                    val = getattr(result, attr)
                    if val is not None:
                        print(f"  {attr}: {str(val)[:1000]}")
        except Exception as e:
            print(f"  Error: {e}")

    # Try listing all benchmark tasks
    print("\n\n=== Listing all benchmark tasks ===")
    try:
        req = ApiListBenchmarkTasksRequest()
        result = bm.benchmark_tasks_api_client.list_benchmark_tasks(req)
        print(f"Result type: {type(result).__name__}")
        for attr in dir(result):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None:
                    val_str = str(val)
                    if len(val_str) > 5000:
                        val_str = val_str[:5000] + "..."
                    print(f"  {attr}: {val_str}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Try listing benchmark models
    print("\n\n=== Listing benchmark models ===")
    try:
        req = ApiListBenchmarkModelsRequest()
        req.page_size = 50
        result = bm.benchmarks_api_client.list_benchmark_models(req)
        print(f"Result type: {type(result).__name__}")
        for attr in dir(result):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None:
                    val_str = str(val)
                    if len(val_str) > 3000:
                        val_str = val_str[:3000] + "..."
                    print(f"  {attr}: {val_str}")
    except Exception as e:
        print(f"  Error: {e}")
