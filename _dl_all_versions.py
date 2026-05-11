"""Download leaderboard_report.json from all kernel versions."""
import os, json, requests

os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import (
    ApiDownloadKernelOutputRequest,
    ApiDownloadKernelOutputZipRequest,
)

api = KaggleApi()
api.authenticate()

OWNER = "taiwofeyijimi"
KERNEL = "cognex-5-benchmark"
OUT = "kaggle_output_benchmark"

target_files = [
    "analysis_output/leaderboard_report.json",
    "cognex5_leaderboard.task.json",
]

run_patterns = [
    "cognex5_leaderboard-run_id_Run_1_google_gemini-2.0-flash.run.json",
    "cognex5_leaderboard-run_id_Run_1_google_gemini-2.5-flash.run.json",
]

with api.build_kaggle_client() as kaggle:
    kac = kaggle.kernels.kernels_api_client

    def download_file(kac, owner, kernel, ver, fpath, outdir):
        """Download a file from a specific kernel version. Handles both Response and HttpRedirect."""
        req = ApiDownloadKernelOutputRequest()
        req.owner_slug = owner
        req.kernel_slug = kernel
        req.version_number = ver
        req.file_path = fpath
        
        result = kac.download_kernel_output(req)
        rtype = type(result).__name__
        
        # Case 1: HttpRedirect - follow the URL
        if hasattr(result, 'target_url') and result.target_url:
            resp = requests.get(result.target_url, allow_redirects=True)
            resp.raise_for_status()
            content = resp.content
        # Case 2: Response object (might be the actual data)
        elif hasattr(result, 'content'):
            content = result.content if isinstance(result.content, bytes) else str(result.content).encode()
        elif hasattr(result, 'text'):
            content = result.text.encode() if isinstance(result.text, str) else result.text
        else:
            # Inspect the result to understand it
            attrs = {a: str(getattr(result, a, '?'))[:100] for a in dir(result) if not a.startswith('_')}
            print(f"    Unknown result type {rtype}: {attrs}")
            return None
        
        vdir = os.path.join(outdir, f"v{ver}")
        os.makedirs(os.path.join(vdir, os.path.dirname(fpath)) if "/" in fpath else vdir, exist_ok=True)
        outpath = os.path.join(vdir, fpath)
        with open(outpath, "wb") as f:
            f.write(content)
        return content

    # Try versions 1..7
    for ver in range(1, 8):
        print(f"\n{'='*60}")
        print(f"=== Version {ver} ===")
        print(f"{'='*60}")
        
        for fpath in target_files + run_patterns:
            try:
                content = download_file(kac, OWNER, KERNEL, ver, fpath, OUT)
                if content:
                    print(f"  {fpath}: {len(content)} bytes")
                    if "leaderboard_report" in fpath:
                        data = json.loads(content)
                        if "entries" in data:
                            for e in data["entries"]:
                                print(f"    Model: {e['model_name']}, CogNEx: {e['overall_score']}, {e['overall_pass_fail']}")
                            
            except Exception as ex:
                err = str(ex)
                if "404" in err:
                    print(f"  {fpath}: 404")
                else:
                    print(f"  {fpath}: ERROR - {err[:150]}")

    # Try scriptVersionId=311143315 as kernel_session_id for zip download
    print(f"\n{'='*60}")
    print("=== Try scriptVersionId=311143315 as kernel_session_id ===")
    print(f"{'='*60}")
    try:
        req2 = ApiDownloadKernelOutputZipRequest()
        req2.kernel_session_id = 311143315
        result = kac.download_kernel_output_zip(req2)
        print(f"  Result type: {type(result).__name__}")
        for attr in dir(result):
            if not attr.startswith("_"):
                print(f"  {attr}: {getattr(result, attr, '?')}")
    except Exception as ex:
        print(f"  ERROR: {ex}")
