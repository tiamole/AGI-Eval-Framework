import json, re
it=json.loads(open('kaggle_dataset/fam_a_items.jsonl',encoding='utf-8').readline())
passage = it['input']['passage']
expected = it['expected']['answer']
print(f"expected: {expected}")
print(f"Passage length: {len(passage)}")
# Search for codes
matches = re.findall(r'[A-Za-z]+\s*\d+', passage)
print(f"Alphanumeric codes in passage: {matches[:15]}")
# Check parts
for part in [expected, expected[:4], expected[-3:]]:
    print(f"  '{part}' in passage? {'Desi' in passage}")
# Show question
print(f"Question: {it['input']['question']}")
# Show passage excerpt (first 800 chars)
print(f"Passage start:\n{passage[:800]}")
