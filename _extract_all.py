"""Extract comprehensive data from all 30 model leaderboard reports for figure generation."""
import os, json, glob

base = r"c:\Users\17067\OneDrive - University of Georgia\Documents\AAA Projects Folder\AGI Eval Framework\kaggle_output"
reports = glob.glob(os.path.join(base, "*", "analysis_output", "leaderboard_report.json"))

all_data = []
for rpath in sorted(reports):
    with open(rpath, "r", encoding="utf-8") as f:
        data = json.load(f)
    for entry in data.get("entries", []):
        model = entry.get("model_name", "?").replace("\ud83e\udd16 ", "")
        rec = {
            "model": model,
            "cognex": entry.get("overall_score", 0),
            "correct": entry.get("total_correct", 0),
            "total": entry.get("total_items", 1500),
            "pass_fail": entry.get("overall_pass_fail", "?"),
            "eval_time": entry.get("eval_time_seconds", 0),
        }
        # Faculty scores
        for fac in entry.get("faculties", []):
            code = fac.get("faculty", "")
            fis = fac.get("fis_score", 0)
            diff = fac.get("by_difficulty", {})
            if code == "learning": rec["L"] = fis; rec["L_diff"] = diff
            elif code == "executive": rec["E"] = fis; rec["E_diff"] = diff
            elif code == "attention": rec["A"] = fis; rec["A_diff"] = diff
            elif code == "metacognition": rec["M"] = fis; rec["M_diff"] = diff
            elif code == "social_cognition": rec["S"] = fis; rec["S_diff"] = diff
            
            # Task family details
            for tf in fac.get("task_families", []):
                tf_code = tf.get("task_family", "")
                rec[tf_code] = tf.get("mean_score", 0)
                rec[f"{tf_code}_diff"] = tf.get("by_difficulty", {})
        
        all_data.append(rec)

all_data.sort(key=lambda x: x["cognex"], reverse=True)

out = os.path.join(base, "..", "all_model_data.json")
with open(out, "w") as f:
    json.dump(all_data, f, indent=2, default=str)
print(f"Saved {len(all_data)} models to {out}")

# Print summary
for i, r in enumerate(all_data):
    print(f"{i+1:>2}. {r['model']:<50} CogNEx={r['cognex']:.4f}  L={r.get('L',0):.4f} E={r.get('E',0):.4f} A={r.get('A',0):.4f} M={r.get('M',0):.4f} S={r.get('S',0):.4f}")
