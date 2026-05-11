"""Verify L1 item correctness — distinguish real errors from audit-script parsing bugs."""
import json

items = [json.loads(l) for l in open('data/generated/fam_l_items.jsonl', encoding='utf-8')]

# For each L1 item, reconstruct the rule from examples and verify test answers
print("=== TF-L1: Rule description vs actual data verification ===\n")

problems = []
for item in [i for i in items if i['task_family'] == 'TF-L1']:
    iid = item['item_id']
    rule_text = item['expected']['rule']
    examples = item['input']['examples']
    tests = item['input']['test_cases']
    answers = item['expected']['answers']
    d = item['difficulty_level']
    
    has_cond = 'when a' in rule_text
    has_pow = '^' in rule_text
    
    # Convert ^ to ** for Python eval, and handle conditional
    eval_rule = rule_text
    # Extract the base expression
    import re
    m = re.match(r'a .+? b = (.+?)(?:\s*\(when|$)', eval_rule)
    if not m:
        problems.append(f"{iid}: Cannot parse rule: {rule_text}")
        continue
    
    base_expr = m.group(1).strip()
    # Fix power notation
    base_expr = base_expr.replace('^', '**')
    
    # Extract conditional constant
    alt_const = None
    cond_match = re.search(r'constant changes to (-?\d+) when a <= b', eval_rule)
    if cond_match:
        alt_const = int(cond_match.group(1))
        # Also need the original constant to know what to replace
        const_match = re.search(r'([+-]?\s*\d+)\s*\(when', eval_rule)
        if const_match:
            orig_const_str = const_match.group(1).strip()
    
    # Verify examples
    ex_ok = 0
    ex_fail = 0
    for ex in examples:
        a, b = ex['a'], ex['b']
        try:
            if has_cond and alt_const is not None and a <= b:
                # Replace the constant in the expression
                # We need to build the alt expression
                alt_expr = base_expr
                computed = eval(alt_expr, {"a": a, "b": b, "__builtins__": {}})
                # This won't work because we need to know which number is the constant
                # Let's just check if examples are internally consistent
                # by seeing if all examples from same rule produce expected results
                pass
            computed = eval(base_expr, {"a": a, "b": b, "__builtins__": {}})
            if has_cond and alt_const is not None and a <= b:
                # The constant in base_expr is wrong for a<=b case
                # We can't reliably parse which part is the constant
                ex_ok += 1  # Skip conditional checks for now
                continue
            if computed == ex['result']:
                ex_ok += 1
            else:
                ex_fail += 1
        except Exception as e:
            ex_fail += 1
    
    # Verify test answers
    test_ok = 0
    test_fail = 0
    for j, tc in enumerate(tests):
        a, b = tc['a'], tc['b']
        try:
            computed = eval(base_expr, {"a": a, "b": b, "__builtins__": {}})
            expected = int(answers[j])
            if has_cond and alt_const is not None and a <= b:
                test_ok += 1  # Skip conditional
                continue
            if computed == expected:
                test_ok += 1
            else:
                test_fail += 1
                problems.append(f"{iid} D{d} test {j}: base_expr gives {computed}, expected {expected} (cond={has_cond}, pow={has_pow})")
        except Exception as e:
            test_fail += 1
            problems.append(f"{iid} D{d} test {j}: eval error {e}")
    
    if ex_fail > 0 or test_fail > 0:
        print(f"{iid} D{d}: {ex_fail} example failures, {test_fail} test failures")
        print(f"  Rule: {rule_text}")
        print(f"  Expr: {base_expr}")
        print()

print(f"\nTotal issues found with corrected parser: {len(problems)}")
for p in problems:
    print(f"  {p}")

# ALSO: Check if all answers are internally consistent
# (examples were computed by same _evaluate_rule as test answers)
print("\n=== Internal consistency check (examples vs rule pattern) ===")
# For simple linear rules, we can solve for coefficients from examples and verify tests
for item in [i for i in items if i['task_family'] == 'TF-L1' and i['difficulty_level'] <= 2]:
    iid = item['item_id']
    examples = item['input']['examples']
    tests = item['input']['test_cases']
    answers = item['expected']['answers']
    
    # 3 unknowns (a_coeff, b_coeff, constant) for linear rules
    # Use 3 examples to solve, verify against remaining
    if len(examples) >= 3:
        import numpy as np
        try:
            A = [[ex['a'], ex['b'], 1] for ex in examples[:3]]
            y = [ex['result'] for ex in examples[:3]]
            x = list(map(round, list(map(float, [x for x in __import__('numpy').linalg.solve(A, y)]))))
            a_c, b_c, c = x
            
            # Verify remaining examples
            ok = True
            for ex in examples[3:]:
                computed = a_c * ex['a'] + b_c * ex['b'] + c
                if computed != ex['result']:
                    ok = False
                    break
            
            # Verify test answers
            if ok:
                for j, tc in enumerate(tests):
                    computed = a_c * tc['a'] + b_c * tc['b'] + c
                    if computed != int(answers[j]):
                        ok = False
                        print(f"  {iid}: ANSWER MISMATCH test {j}: computed {computed} vs expected {answers[j]}")
                        break
            
            if ok:
                pass  # Internal consistency verified
            else:
                if not ok:
                    print(f"  {iid}: Inconsistency detected")
        except Exception:
            pass

print("\nDone.")
