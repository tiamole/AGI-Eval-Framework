import json
with open('data/generated/fam_e_items.jsonl', encoding='utf-8') as f:
    items = [json.loads(l) for l in f]
e2 = [it for it in items if it['task_family']=='TF-E2']

for it in e2[:6]:
    inp = it['input']
    habit = inp.get('habit_description','')[:100]
    override = inp.get('override_instruction','')[:100]
    domain = inp.get('domain','')
    print(f"{it['item_id']}: domain={domain}")
    print(f"  habit: {habit}")
    print(f"  override: {override}")
    for t in inp.get('training_items',[])[:2]:
        print(f"  train: {t}")
    for c in inp.get('critical_items',[])[:2]:
        print(f"  crit:  {c}")
    print()
