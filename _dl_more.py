"""Download .run.json for Qwen in version 4 - try various filename patterns."""
import os, json, requests

os.environ["KAGGLE_API_TOKEN"] = "KGAT_61391708ae63a9e6c10fe6776f440c8c"

from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import ApiDownloadKernelOutputRequest

api = KaggleApi()
api.authenticate()

OWNER = "taiwofeyijimi"
KERNEL = "cognex-5-benchmark"
OUT = "kaggle_output_benchmark"

# Possible run.json filenames for Qwen model
qwen_patterns = [
    "cognex5_leaderboard-run_id_Run_1_qwen_qwen3-next-80b-a3b-instruct.run.json",
    "cognex5_leaderboard-run_id_Run_1_qwen_qwen3-next-80b-a3b.run.json",
    "cognex5_leaderboard-run_id_Run_1_qwen_qwen3-next-80b.run.json",
]

# Also check: what if v2/v3 have run files but different leaderboard location?
# Try some alternative file paths for v2 and v3
alt_files = [
    "leaderboard_report.json",  # maybe not in analysis_output/
    "output/leaderboard_report.json",
    "analysis_output/leaderboard_report.json",
    "cognex5_leaderboard.task.json",
]

def download_file(kac, fpath, ver):
    req = ApiDownloadKernelOutputRequest()
    req.owner_slug = OWNER
    req.kernel_slug = KERNEL
    req.version_number = ver
    req.file_path = fpath
    result = kac.download_kernel_output(req)
    if hasattr(result, 'target_url') and result.target_url:
        resp = requests.get(result.target_url, allow_redirects=True)
        resp.raise_for_status()
        return resp.content
    elif hasattr(result, 'content'):
        return result.content if isinstance(result.content, bytes) else str(result.content).encode()
    return None

with api.build_kaggle_client() as kaggle:
    kac = kaggle.kernels.kernels_api_client

    # 1. Try Qwen run.json patterns in v4
    print("=== Version 4: Qwen run.json ===")
    for pat in qwen_patterns:
        try:
            content = download_file(kac, pat, 4)
            if content:
                vdir = os.path.join(OUT, "v4")
                os.makedirs(vdir, exist_ok=True)
                with open(os.path.join(vdir, pat), "wb") as f:
                    f.write(content)
                print(f"  FOUND: {pat} ({len(content)} bytes)")
                break
        except Exception as ex:
            print(f"  {pat}: {str(ex)[:100]}")

    # 2. Also try gemini-2.0-flash patterns in v4/v5
    gemini_patterns = [
        "cognex5_leaderboard-run_id_Run_1_google_gemini-2.0-flash.run.json",
        "cognex5_leaderboard-run_id_Run_1_google_gemini-2.5-flash-lite.run.json",
    ]
    for ver in [4, 5]:
        print(f"\n=== Version {ver}: other run.json patterns ===")
        for pat in gemini_patterns + qwen_patterns:
            try:
                content = download_file(kac, pat, ver)
                if content:
                    vdir = os.path.join(OUT, f"v{ver}")
                    os.makedirs(vdir, exist_ok=True)
                    with open(os.path.join(vdir, pat), "wb") as f:
                        f.write(content)
                    print(f"  FOUND: {pat} ({len(content)} bytes)")
            except Exception as ex:
                err = str(ex)
                if "404" in err:
                    pass  # skip
                else:
                    print(f"  {pat}: {err[:80]}")

    # 3. Try scriptVersionId=311143315 - use the kernel output download with different approach
    # Check if there's a version we're missing. Try higher version numbers
    print(f"\n=== Trying higher version numbers (8-20) ===")
    for ver in range(8, 21):
        try:
            content = download_file(kac, "analysis_output/leaderboard_report.json", ver)
            if content:
                data = json.loads(content)
                if "entries" in data:
                    for e in data["entries"]:
                        print(f"  v{ver}: {e['model_name']}, CogNEx={e['overall_score']}")
                vdir = os.path.join(OUT, f"v{ver}")
                os.makedirs(os.path.join(vdir, "analysis_output"), exist_ok=True)
                with open(os.path.join(vdir, "analysis_output", "leaderboard_report.json"), "wb") as f:
                    f.write(content)
        except:
            pass  # skip 404s silently

    # 4. Try direct HTTP approach with scriptVersionId
    print(f"\n=== Direct HTTP with scriptVersionId=311143315 ===")
    # The Kaggle API has a kernels/output endpoint
    import base64
    token = os.environ["KAGGLE_API_TOKEN"]
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    
    # Try the kernels output API with version parameter
    urls = [
        f"https://www.kaggle.com/api/v1/kernels/output/{OWNER}/{KERNEL}?version=4",
        f"https://www.kaggle.com/api/v1/kernels/output/{OWNER}/{KERNEL}?version=5",
    ]
    for url in urls:
        try:
            resp = requests.get(url, headers=headers, stream=True)
            print(f"  {url.split('?')[1]}: {resp.status_code} ({resp.headers.get('content-type', '?')})")
            if resp.status_code == 200:
                ct = resp.headers.get('content-type', '')
                if 'zip' in ct or 'octet' in ct:
                    ver_num = url.split('=')[-1]
                    outpath = os.path.join(OUT, f"v{ver_num}_output.zip")
                    with open(outpath, "wb") as f:
                        for chunk in resp.iter_content(8192):
                            f.write(chunk)
                    print(f"    Saved: {outpath} ({os.path.getsize(outpath)} bytes)")
        except Exception as ex:
            print(f"  ERROR: {ex}")
