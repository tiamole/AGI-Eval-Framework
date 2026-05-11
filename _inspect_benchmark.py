"""Inspect the benchmark notebook and try to get all version outputs."""
import json
import os

# Read the pulled notebook
nb = json.load(open("cognex-5-benchmark.ipynb", "r", encoding="utf-8"))
print(f"Total cells: {len(nb['cells'])}")
for i, c in enumerate(nb["cells"]):
    src = c["source"]
    first_line = src[0][:120].strip() if src else "(empty)"
    print(f"  Cell {i} [{c['cell_type']}]: {first_line}")

# Check what's in the already-downloaded benchmark output
print("\n=== Files in kaggle_output_benchmark/ ===")
for root, dirs, files in os.walk("kaggle_output_benchmark"):
    for f in files:
        path = os.path.join(root, f)
        size = os.path.getsize(path)
        if ".run.json" in f or "leaderboard" in f.lower() or "report" in f.lower():
            print(f"  ** {path} ({size:,} bytes)")
        elif size > 100000:
            print(f"  {path} ({size:,} bytes)")

# Check the run.json to see if it contains multiple model runs
print("\n=== Checking run.json for model info ===")
run_files = []
for root, dirs, files in os.walk("kaggle_output_benchmark"):
    for f in files:
        if ".run.json" in f:
            run_files.append(os.path.join(root, f))

for rf in run_files:
    print(f"\nFile: {rf}")
    with open(rf, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if isinstance(data, dict):
        print(f"  Keys: {list(data.keys())}")
        if "run_id" in data:
            print(f"  run_id: {data['run_id']}")
        if "model" in data:
            print(f"  model: {data['model']}")
        # Check for nested runs or model list
        for k, v in data.items():
            if isinstance(v, list) and len(v) > 0:
                print(f"  {k}: list of {len(v)} items, first type: {type(v[0]).__name__}")
            elif isinstance(v, dict):
                print(f"  {k}: dict with keys {list(v.keys())[:10]}")
            else:
                val_str = str(v)[:200]
                print(f"  {k}: {val_str}")

# Check leaderboard_report.json
print("\n=== Checking leaderboard_report.json ===")
for root, dirs, files in os.walk("kaggle_output_benchmark"):
    for f in files:
        if "leaderboard_report" in f:
            path = os.path.join(root, f)
            with open(path, "r", encoding="utf-8") as fh:
                report = json.load(fh)
            print(f"\nFile: {path}")
            if isinstance(report, dict):
                print(f"  Keys: {list(report.keys())}")
                if "models" in report:
                    print(f"  Models: {len(report['models'])}")
                    for m in report["models"]:
                        if isinstance(m, dict):
                            print(f"    {m.get('model_name', m.get('name', '?'))}: {m.get('cognex_score', m.get('score', '?'))}")
                if "model_name" in report:
                    print(f"  Single model: {report['model_name']}")
                if "cognex_composite" in report:
                    print(f"  Score: {report['cognex_composite']}")
                # Print top-level summary
                for k in ["model_name", "cognex_composite", "pass_fail", "total_correct", "total_items"]:
                    if k in report:
                        print(f"  {k}: {report[k]}")
