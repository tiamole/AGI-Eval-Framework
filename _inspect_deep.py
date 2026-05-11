"""Deep inspection of benchmark output files."""
import json

# Check leaderboard_report.json in detail
print("=== leaderboard_report.json ===")
with open("kaggle_output_benchmark/analysis_output/leaderboard_report.json", "r", encoding="utf-8") as f:
    report = json.load(f)

for k, v in report.items():
    if isinstance(v, list):
        print(f"\n{k}: list of {len(v)} items")
        for i, item in enumerate(v[:5]):
            print(f"  [{i}]: {json.dumps(item, indent=4)[:500]}")
    elif isinstance(v, dict):
        print(f"\n{k}: dict")
        print(json.dumps(v, indent=2)[:2000])
    else:
        print(f"\n{k}: {v}")

# Check modelVersion in run.json
print("\n\n=== run.json modelVersion & results ===")
with open("kaggle_output_benchmark/cognex5_leaderboard-run_id_Run_1_google_gemini-2.0-flash.run.json", "r", encoding="utf-8") as f:
    run = json.load(f)

print(f"modelVersion: {json.dumps(run['modelVersion'], indent=2)}")
print(f"results: {json.dumps(run['results'], indent=2)[:1000]}")
print(f"\nassertions summary:")
for a in run["assertions"]:
    print(f"  {a.get('name', '?')}: passed={a.get('passed', '?')}, value={str(a.get('value', '?'))[:80]}")

# Check taskVersion
print(f"\ntaskVersion name: {run['taskVersion'].get('name')}")
print(f"taskVersion versionNumber: {run['taskVersion'].get('versionNumber')}")
