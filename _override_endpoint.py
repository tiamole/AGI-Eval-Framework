"""Override the SDK endpoint to use www.kaggle.com and try various workarounds."""
import os
import json
os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"
os.environ["KAGGLE_API_ENDPOINT"] = "https://www.kaggle.com/api"

from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.benchmarks.types.benchmark_tasks_api_service import (
    ApiBenchmarkTaskSlug,
    ApiListBenchmarkTaskRunsRequest,
    ApiDownloadBenchmarkTaskRunOutputRequest,
    ApiGetBenchmarkTaskRequest,
    ApiListBenchmarkTasksRequest,
)
from kagglesdk.kaggle_env import KaggleEnv

api = KaggleApi()
api.authenticate()

with api.build_kaggle_client() as kaggle:
    # Monkey-patch the endpoint to try different base URLs
    client = kaggle.benchmarks.benchmark_tasks_api_client._client
    
    # Store original
    original_get_url = client._get_request_url
    
    # Try with different base URLs
    base_urls = [
        "https://www.kaggle.com/api",  # -> /api/v1/...
    ]
    
    for base in base_urls:
        print(f"\n{'='*60}")
        print(f"Testing with base: {base}")
        client._endpoint = base
        client._env = KaggleEnv.STAGING  # Force non-prod path (adds /api prefix)
        
        # Check what URL it generates
        url = client._get_request_url("benchmarks.BenchmarkTasksApiService", "ListBenchmarkTaskRuns")
        print(f"  Generated URL: {url}")
    
    # Now try with the exact internal API URL pattern
    # Override to use www.kaggle.com with /api/i/ path
    print("\n\nTrying direct monkey-patch approach...")
    
    # Override _get_request_url to use www.kaggle.com/api/i/
    def custom_get_url(self, service_name, request_name):
        return f"https://www.kaggle.com/api/i/{service_name}/{request_name}"
    
    import types
    client._get_request_url = types.MethodType(custom_get_url, client)
    
    # Verify URL
    url = client._get_request_url("benchmarks.BenchmarkTasksApiService", "ListBenchmarkTaskRuns")
    print(f"Custom URL: {url}")
    
    # Try listing tasks
    print("\n=== ListBenchmarkTasks ===")
    try:
        req = ApiListBenchmarkTasksRequest()
        result = kaggle.benchmarks.benchmark_tasks_api_client.list_benchmark_tasks(req)
        print(f"Result: {type(result).__name__}")
        for attr in sorted(dir(result)):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None:
                    print(f"  {attr}: {str(val)[:2000]}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Try listing runs
    print("\n=== ListBenchmarkTaskRuns ===")
    try:
        slug = ApiBenchmarkTaskSlug()
        slug.owner_slug = "taiwofeyijimi"
        slug.task_slug = "cognex5-leaderboard"
        
        req = ApiListBenchmarkTaskRunsRequest()
        req.task_slug = slug
        req.page_size = 100
        
        print(f"Request body: {json.dumps(ApiListBenchmarkTaskRunsRequest.to_dict(req), indent=2)}")
        
        result = kaggle.benchmarks.benchmark_tasks_api_client.list_benchmark_task_runs(req)
        print(f"Result: {type(result).__name__}")
        for attr in sorted(dir(result)):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None:
                    val_str = str(val)
                    if len(val_str) > 3000:
                        val_str = val_str[:3000] + "..."
                    print(f"  {attr}: {val_str}")
    except Exception as e:
        print(f"  Error: {e}")
    
    # Try getting the task
    print("\n=== GetBenchmarkTask ===")
    try:
        slug = ApiBenchmarkTaskSlug()
        slug.owner_slug = "taiwofeyijimi"
        slug.task_slug = "cognex5-leaderboard"
        
        req = ApiGetBenchmarkTaskRequest()
        req.slug = slug
        
        result = kaggle.benchmarks.benchmark_tasks_api_client.get_benchmark_task(req)
        print(f"Result: {type(result).__name__}")
        for attr in sorted(dir(result)):
            if not attr.startswith("_"):
                val = getattr(result, attr)
                if val is not None:
                    print(f"  {attr}: {str(val)[:1000]}")
    except Exception as e:
        print(f"  Error: {e}")
