import os
base = r"c:\Users\17067\OneDrive - University of Georgia\Documents\AAA Projects Folder\AGI Eval Framework\kaggle_output"
skip = {"analysis_output", "data", "src", "__pycache__"}
dirs = sorted([d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)) and d not in skip])
print(f"Total model folders: {len(dirs)}")
for d in dirs:
    rpath = os.path.join(base, d, "analysis_output", "leaderboard_report.json")
    status = "OK" if os.path.exists(rpath) else "MISSING"
    print(f"  {status}: {d}")
