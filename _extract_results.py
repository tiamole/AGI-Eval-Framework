"""Extract and summarize all leaderboard results from kaggle_output directories."""
import os, json, glob

base = r"c:\Users\17067\OneDrive - University of Georgia\Documents\AAA Projects Folder\AGI Eval Framework\kaggle_output"

reports = glob.glob(os.path.join(base, "**/leaderboard_report.json"), recursive=True)
print(f"Found {len(reports)} leaderboard_report.json files\n")

all_entries = []
for rpath in sorted(reports):
    folder = os.path.basename(os.path.dirname(os.path.dirname(rpath)))
    with open(rpath, "r", encoding="utf-8") as f:
        data = json.load(f)
    for entry in data.get("entries", []):
        entry["_folder"] = folder
        all_entries.append(entry)

# Sort by CogNEx score descending
all_entries.sort(key=lambda e: e.get("overall_score", 0), reverse=True)

print(f"{'Rank':<5} {'Model':<50} {'CogNEx':>7} {'Correct':>10} {'Pass/Fail':>10} {'L':>7} {'E':>7} {'A':>7} {'M':>7} {'S':>7} {'CBI':>6}")
print("-" * 135)

for i, e in enumerate(all_entries, 1):
    model = e.get("model_name", "?")[:48]
    cognex = e.get("overall_score", 0)
    correct = e.get("total_correct", 0)
    total = e.get("total_items", 1500)
    pf = e.get("overall_pass_fail", "?")
    
    # Faculty scores
    cp = e.get("cogprint", {})
    fv = cp.get("faculty_vector", {})
    L = fv.get("L", 0)
    E = fv.get("E", 0)
    A = fv.get("A", 0)
    M = fv.get("M", 0)
    S = fv.get("S", 0)
    
    # Also get from faculties array if available
    for fac in e.get("faculties", []):
        code = fac.get("faculty", "")
        fis = fac.get("fis_score", 0)
        if code == "learning": L = fis
        elif code == "executive": E = fis
        elif code == "attention": A = fis
        elif code == "metacognition": M = fis
        elif code == "social_cognition": S = fis

    # Cognitive Balance Index
    scores = [L, E, A, M, S]
    if max(scores) > 0:
        cbi = min(scores) / max(scores)
    else:
        cbi = 0
    
    eval_time = e.get("eval_time_seconds", 0)
    
    print(f"{i:<5} {model:<50} {cognex:>7.4f} {correct:>5}/{total:<4} {pf:>10} {L:>7.4f} {E:>7.4f} {A:>7.4f} {M:>7.4f} {S:>7.4f} {cbi:>6.3f}")

# Summary stats
print(f"\n{'='*80}")
print(f"Total models evaluated: {len(all_entries)}")
passing = [e for e in all_entries if e.get("overall_pass_fail") == "PASS"]
print(f"Models passing (CogNEx >= 0.50): {len(passing)}")
if all_entries:
    avg = sum(e.get("overall_score", 0) for e in all_entries) / len(all_entries)
    print(f"Mean CogNEx: {avg:.4f}")
    print(f"Max CogNEx: {all_entries[0].get('overall_score', 0):.4f} ({all_entries[0].get('model_name', '?')})")
    print(f"Min CogNEx: {all_entries[-1].get('overall_score', 0):.4f} ({all_entries[-1].get('model_name', '?')})")

# Faculty averages
print(f"\nFaculty averages across all models:")
fac_totals = {"L": [], "E": [], "A": [], "M": [], "S": []}
for e in all_entries:
    for fac in e.get("faculties", []):
        code = fac.get("faculty", "")
        fis = fac.get("fis_score", 0)
        if code == "learning": fac_totals["L"].append(fis)
        elif code == "executive": fac_totals["E"].append(fis)
        elif code == "attention": fac_totals["A"].append(fis)
        elif code == "metacognition": fac_totals["M"].append(fis)
        elif code == "social_cognition": fac_totals["S"].append(fis)

for fcode, vals in fac_totals.items():
    if vals:
        avg_f = sum(vals) / len(vals)
        pass_f = sum(1 for v in vals if v >= 0.50)
        print(f"  {fcode}: mean={avg_f:.4f}, pass_rate={pass_f}/{len(vals)}")

# Difficulty discrimination across models
print(f"\nDifficulty discrimination (mean across models):")
for e in all_entries[:3]:
    model = e.get("model_name", "?")[:40]
    for fac in e.get("faculties", []):
        diff = fac.get("by_difficulty", {})
        if diff:
            vals = [diff.get(str(d), diff.get(d, 0)) for d in range(1, 6)]
            break
