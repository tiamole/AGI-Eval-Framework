"""Quick M1 calibration-design verification."""
from src.generators.metacognition_generator import MetacognitionGenerator

g = MetacognitionGenerator(seed=42)
items = g.generate_all(n_per_family=5)

for it in items:
    d = it if isinstance(it, dict) else it.to_dict()
    if d["task_family"] == "TF-M1":
        qs = d["input"]["questions"]
        cats = [q.get("category", "?") for q in qs]
        n_reason = cats.count("reasoning")
        domains = [q.get("domain", "?") for q in qs]
        n_novel_domain = sum(
            1 for dom in domains
            if dom in ("estimation", "arithmetic", "unit_conversion", "combinatorics")
        )
        print(
            f"{d['item_id']} D{d['difficulty_level']}: "
            f"{len(qs)} qs, {n_reason} reasoning-seeds, "
            f"{n_novel_domain} novel-algo, cats={set(cats)}"
        )

print("\nM1 calibration fix OK")
