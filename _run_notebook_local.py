"""Run cognex5_notebook.ipynb locally, skipping Kaggle-only cells."""
import json, sys, traceback

NB_PATH = "kaggle_notebook/cognex5_notebook.ipynb"

# Cell indices (0-based) to SKIP because they require kaggle_benchmarks or %choose magic
SKIP_CELLS = {
    39,  # Cell 40: %%writefile cognex5_leaderboard.py (huge, already on disk)
    40,  # Cell 41: leaderboard runner (kaggle_benchmarks)
    41,  # Cell 42: %choose cognex5_leaderboard
    43,  # Cell 44: leaderboard results display (depends on cell 41)
}

with open(NB_PATH, encoding="utf-8") as f:
    nb = json.load(f)

cells = nb["cells"]
code_cells = [(i, c) for i, c in enumerate(cells) if c["cell_type"] == "code"]

print(f"Total cells: {len(cells)}, Code cells: {len(code_cells)}")
print(f"Skipping cell indices: {sorted(SKIP_CELLS)}")
print("=" * 60)

namespace = {"__name__": "__main__"}
failures = []

for idx, cell in code_cells:
    src = "".join(cell["source"]).strip()
    if not src:
        continue
    if idx in SKIP_CELLS:
        print(f"\n--- Cell {idx+1} (index {idx}): SKIPPED (Kaggle-only) ---")
        continue

    # Handle %%writefile magic
    if src.startswith("%%writefile"):
        lines = src.split("\n")
        magic_line = lines[0]
        fname = magic_line.replace("%%writefile", "").strip()
        content = "\n".join(lines[1:]) + "\n"
        print(f"\n--- Cell {idx+1} (index {idx}): %%writefile {fname} ---")
        import os
        os.makedirs(os.path.dirname(fname) if os.path.dirname(fname) else ".", exist_ok=True)
        with open(fname, "w", encoding="utf-8") as wf:
            wf.write(content)
        print(f"  Wrote {len(content)} bytes to {fname}")
        continue

    # Handle %choose or other IPython magics
    if src.startswith("%"):
        print(f"\n--- Cell {idx+1} (index {idx}): SKIPPED (IPython magic) ---")
        print(f"  {src[:80]}")
        continue

    # Regular Python cell
    label = src.split("\n")[0][:80]
    print(f"\n--- Cell {idx+1} (index {idx}): {label} ---")
    try:
        exec(compile(src, f"<cell_{idx+1}>", "exec"), namespace)
        print(f"  OK")
    except SystemExit as e:
        print(f"  SystemExit({e.code})")
        if e.code != 0:
            failures.append((idx+1, f"SystemExit({e.code})"))
    except Exception as e:
        tb = traceback.format_exc()
        print(f"  FAILED: {e}")
        print(tb[-500:])
        failures.append((idx+1, str(e)))

print("\n" + "=" * 60)
if failures:
    print(f"FAILURES: {len(failures)}")
    for cell_num, err in failures:
        print(f"  Cell {cell_num}: {err}")
    sys.exit(1)
else:
    print("ALL CELLS PASSED")
    sys.exit(0)
