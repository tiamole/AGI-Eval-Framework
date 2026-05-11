"""Get all benchmark task runs using correct types."""
import os
import json
os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.benchmarks.types.benchmark_tasks_api_service import (
    ApiBenchmarkTaskSlug,
    ApiListBenchmarkTaskRunsRequest,
    ApiDownloadBenchmarkTaskRunOutputRequest,
    ApiGetBenchmarkTaskRequest,
    ApiBenchmarkTaskRun,
)

api = KaggleApi()
api.authenticate()

with api.build_kaggle_client() as kaggle:
    bm = kaggle.benchmarks
    
    # Create a proper task slug
    task_slug = ApiBenchmarkTaskSlug()
    task_slug.owner_slug = "taiwofeyijimi"
    task_slug.task_slug = "cognex5-leaderboard"
    
    # Try getting the benchmark task info first
    print("=== Getting benchmark task ===")
    try:
        req = ApiGetBenchmarkTaskRequest()
        req.slug = task_slug
        result = bm.benchmark_tasks_api_client.get_benchmark_task(req)
        print(f"Result type: {type(result).__name__}")
        for attr in sorted(dir(result)):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None:
                    val_str = str(val)
                    if len(val_str) > 1000:
                        val_str = val_str[:1000] + "..."
                    print(f"  {attr}: {val_str}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Now list all task runs
    print("\n\n=== Listing benchmark task runs ===")
    try:
        req = ApiListBenchmarkTaskRunsRequest()
        req.task_slug = task_slug
        req.page_size = 100
        result = bm.benchmark_tasks_api_client.list_benchmark_task_runs(req)
        print(f"Result type: {type(result).__name__}")
        
        # Print each run
        runs = getattr(result, 'benchmark_task_runs', None) or getattr(result, 'runs', None) or []
        if not runs:
            # Try to find the runs in the result
            for attr in sorted(dir(result)):
                if not attr.startswith("_"):
                    val = getattr(result, attr)
                    if val is not None:
                        val_str = str(val)
                        if len(val_str) > 5000:
                            val_str = val_str[:5000] + "..."
                        print(f"  {attr}: {val_str}")
        else:
            print(f"\nTotal runs: {len(runs)}")
            for i, run in enumerate(runs):
                print(f"\n--- Run {i+1} ---")
                for attr in sorted(dir(run)):
                    if not attr.startswith("_"):
                        val = getattr(run, attr)
                        if val is not None:
                            val_str = str(val)
                            if len(val_str) > 300:
                                val_str = val_str[:300] + "..."
                            print(f"  {attr}: {val_str}")
    except Exception as e:
        print(f"  Error: {e}")
        import traceback
        traceback.print_exc()
    
    # Also try with underscore version of slug
    print("\n\n=== Trying with underscore slug ===")
    try:
        task_slug2 = ApiBenchmarkTaskSlug()
        task_slug2.owner_slug = "taiwofeyijimi"
        task_slug2.task_slug = "cognex5_leaderboard"
        
        req = ApiListBenchmarkTaskRunsRequest()
        req.task_slug = task_slug2
        req.page_size = 100
        result = bm.benchmark_tasks_api_client.list_benchmark_task_runs(req)
        print(f"Result type: {type(result).__name__}")
        for attr in sorted(dir(result)):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None:
                    val_str = str(val)
                    if len(val_str) > 5000:
                        val_str = val_str[:5000] + "..."
                    print(f"  {attr}: {val_str}")
    except Exception as e:
        print(f"  Error: {e}")
