import json

files = [
    'kaggle_dataset/fam_l_items.jsonl',
    'kaggle_dataset/fam_a_items.jsonl',
    'kaggle_dataset/fam_e_items.jsonl',
    'kaggle_dataset/fam_m_items.jsonl',
    'kaggle_dataset/fam_s_items.jsonl',
]
for f in files:
    with open(f, encoding='utf-8') as fh:
        item = json.loads(fh.readline())
    print(f"=== {f} ===")
    print(f"Top keys: {sorted(item.keys())}")
    iid = item.get("item_id", "MISSING")
    print(f"  item_id: {iid}")
    tf = item.get("task_family", "MISSING")
    print(f"  task_family: {tf}")
    fac = item.get("faculty", "MISSING")
    print(f"  faculty: {fac}")
    print()
    # Print ALL keys with type/preview
    for k in sorted(item.keys()):
        v = item[k]
        if isinstance(v, dict):
            print(f"  {k}: dict({len(v)} keys) -> {sorted(v.keys())[:8]}")
        elif isinstance(v, list):
            print(f"  {k}: list[{len(v)}]")
        elif isinstance(v, str) and len(str(v)) > 80:
            print(f"  {k}: {type(v).__name__}({len(str(v))} chars)")
        else:
            print(f"  {k}: {repr(v)}")
    print()
