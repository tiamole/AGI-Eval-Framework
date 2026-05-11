#!/usr/bin/env python3
"""
kaggle_setup.py
================
Prepares TWO separate Kaggle uploads:

  1. kaggle_dataset/   — Data-only Kaggle Dataset (JSONL + calibration JSON)
  2. kaggle_notebook/  — Self-contained notebook that writes all .py
                         source code to disk via %%writefile, then runs
                         the full pipeline.

Usage:
    python kaggle_setup.py [--username YOUR_KAGGLE_USERNAME]
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import stat
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATASET_PKG = ROOT / "kaggle_dataset"
NOTEBOOK_PKG = ROOT / "kaggle_notebook"


def _force_rmtree(path: Path) -> None:
    """Remove directory tree, handling OneDrive / read-only locks on Windows."""
    def _onerror(func, fpath, _exc_info):
        os.chmod(fpath, stat.S_IWRITE)
        func(fpath)
    for attempt in range(3):
        try:
            shutil.rmtree(path, onerror=_onerror)
            return
        except PermissionError:
            time.sleep(1)
    # Last resort: just overwrite in place
    shutil.rmtree(path, ignore_errors=True)


# ── Data files for the Dataset package ───────────────────────────────────

DATA_FILES = [
    "data/generated/fam_a_items.jsonl",
    "data/generated/fam_e_items.jsonl",
    "data/generated/fam_l_items.jsonl",
    "data/generated/fam_m_items.jsonl",
    "data/generated/fam_s_items.jsonl",
    "data/generated/calibration_report.json",
]

# ── Source files to embed in the notebook via %%writefile ────────────────

SOURCE_FILES = [
    # Package inits
    "src/__init__.py",
    "src/generators/__init__.py",
    "src/pilot_calibration/__init__.py",
    "src/scoring/__init__.py",
    "src/analysis/__init__.py",
    # Generators
    "src/generators/learning_generator.py",
    "src/generators/executive_generator.py",
    "src/generators/attention_generator.py",
    "src/generators/metacognition_generator.py",
    "src/generators/social_cognition_generator.py",
    # Calibration
    "src/pilot_calibration/calibration_runner.py",
    # Scoring
    "src/scoring/hcsa.py",
    "src/scoring/rubric_scorers.py",
    # Analysis
    "src/analysis/model_simulator.py",
    "src/analysis/psychometrics.py",
    "src/analysis/visualizations.py",
    # Runners
    "run_cognex5.py",
    "run_discrimination_analysis.py",
    # QA
    "_audit.py",
    "_test_scoring.py",
    "_check_dupes.py",
]


def create_dataset_package(username: str) -> None:
    """Create the data-only Kaggle Dataset package."""
    print("=" * 60)
    print("STEP 1: Creating Data-Only Kaggle Dataset")
    print("=" * 60)

    if DATASET_PKG.exists():
        _force_rmtree(DATASET_PKG)
    DATASET_PKG.mkdir(parents=True, exist_ok=True)

    # Copy data files flat (no nested dirs — easy Kaggle access)
    for rel in DATA_FILES:
        src = ROOT / rel
        fname = Path(rel).name
        dst = DATASET_PKG / fname
        if src.exists():
            shutil.copy2(src, dst)
            print(f"  + {fname}")
        else:
            print(f"  ! MISSING: {rel}")

    # dataset-metadata.json
    meta = {
        "title": "COGNEX-5 Evaluation Dataset",
        "id": f"{username}/cognex5-evaluation-dataset",
        "licenses": [{"name": "CC-BY-4.0"}],
        "keywords": [
            "agi", "evaluation", "benchmark", "psychometrics",
            "cognitive-science", "irt", "cognex5"
        ],
        "resources": [
            {"path": "fam_l_items.jsonl", "description": "Learning faculty: 300 items (TF-L1, L2, L3)"},
            {"path": "fam_e_items.jsonl", "description": "Executive function faculty: 300 items (TF-E1, E2, E3)"},
            {"path": "fam_a_items.jsonl", "description": "Attention faculty: 300 items (TF-A1, A2, A3)"},
            {"path": "fam_m_items.jsonl", "description": "Metacognition faculty: 300 items (TF-M1, M2, M3)"},
            {"path": "fam_s_items.jsonl", "description": "Social cognition faculty: 300 items (TF-S1, S2, S3)"},
            {"path": "calibration_report.json", "description": "Pilot calibration report with difficulty bands"},
        ],
    }
    (DATASET_PKG / "dataset-metadata.json").write_text(
        json.dumps(meta, indent=2), encoding="utf-8")
    print(f"  + dataset-metadata.json")
    n_files = sum(1 for _ in DATASET_PKG.iterdir() if _.is_file())
    print(f"\n  Dataset package: {DATASET_PKG}  ({n_files} files)")


def create_notebook_package(username: str) -> None:
    """Create the self-contained Kaggle Notebook."""
    print("\n" + "=" * 60)
    print("STEP 2: Creating Self-Contained Kaggle Notebook")
    print("=" * 60)

    if NOTEBOOK_PKG.exists():
        _force_rmtree(NOTEBOOK_PKG)
    NOTEBOOK_PKG.mkdir(parents=True, exist_ok=True)

    cells = []

    # ── Cell 0: Title ────────────────────────────────────────────────
    cells.append(_md(
        "# COGNEX-5: Cognitive Orchestra for General Intelligence\n"
        "## Nexus Evaluation across Five Faculties\n\n"
        "**Kaggle x Google DeepMind: Measuring Progress Toward AGI**\n\n"
        "This notebook is **fully self-contained**. It:\n"
        "1. Writes all source modules to disk (via `%%writefile`)\n"
        "2. Loads the pre-generated 1500-item evaluation dataset\n"
        "3. Runs discriminatory power analysis with IRT psychometrics\n"
        "4. Produces 7 publication-quality visualizations\n"
        "5. Runs the 23-test scoring validation + 11-point quality audit\n\n"
        "**No external code uploads needed.** Only the COGNEX-5 Evaluation "
        "Dataset (6 data files) is required as input data.\n"
    ))

    # ── Cell 1: Environment setup ────────────────────────────────────
    cells.append(_md("## Step 0: Environment Setup"))
    cells.append(_code(
        "import os, sys, subprocess\n\n"
        "ON_KAGGLE = os.path.exists('/kaggle/input')\n"
        "if ON_KAGGLE:\n"
        "    WORK = '/kaggle/working'\n"
        "    INPUT = '/kaggle/input/cognex5-evaluation-dataset'\n"
        "else:\n"
        "    WORK = os.getcwd()\n"
        "    INPUT = os.path.join(WORK, 'data', 'generated')\n\n"
        "os.chdir(WORK)\n"
        "sys.path.insert(0, WORK)\n\n"
        "print(f'Working directory: {WORK}')\n"
        "print(f'Data input:        {INPUT}')\n"
        "print(f'On Kaggle:         {ON_KAGGLE}')\n"
    ))

    # ── Cell 2: Create directory structure ───────────────────────────
    cells.append(_md(
        "## Step 1: Write Source Code to Disk\n\n"
        "Each `%%writefile` cell below creates a `.py` module on disk. "
        "This is the standard Kaggle pattern for multi-file Python projects — "
        "all code lives in the notebook, nothing external."
    ))
    cells.append(_code(
        "import os\n"
        "for d in ['src', 'src/generators', 'src/pilot_calibration',\n"
        "          'src/scoring', 'src/analysis', 'data/generated',\n"
        "          'analysis_output', 'analysis_output/figures']:\n"
        "    os.makedirs(d, exist_ok=True)\n"
        "print('Directory structure created.')\n"
    ))

    # ── Cells: %%writefile for each source file ──────────────────────
    for rel in SOURCE_FILES:
        src_path = ROOT / rel
        if not src_path.exists():
            print(f"  ! MISSING: {rel}")
            continue
        content = src_path.read_text(encoding="utf-8")
        cells.append(_writefile_cell(rel, content))
        print(f"  + {rel}  ({len(content.splitlines())} lines)")

    # ── Copy dataset from Kaggle input ───────────────────────────────
    cells.append(_md("## Step 2: Load Evaluation Dataset"))
    cells.append(_code(
        "import shutil, glob\n\n"
        "data_dir = os.path.join(WORK, 'data', 'generated')\n"
        "if ON_KAGGLE:\n"
        "    for f in glob.glob(os.path.join(INPUT, '*')):\n"
        "        dst = os.path.join(data_dir, os.path.basename(f))\n"
        "        if not os.path.exists(dst):\n"
        "            shutil.copy2(f, dst)\n"
        "            print(f'  Copied: {os.path.basename(f)}')\n\n"
        "# Verify\n"
        "jsonl_files = glob.glob(os.path.join(data_dir, 'fam_*_items.jsonl'))\n"
        "total_items = sum(1 for f in jsonl_files for _ in open(f))\n"
        "print(f'Dataset: {total_items} items in {len(jsonl_files)} files')\n"
    ))

    # ── Discrimination analysis ──────────────────────────────────────
    cells.append(_md(
        "## Step 3: Discriminatory Power Analysis\n\n"
        "Simulates 50 model profiles spanning weak-to-frontier ability, "
        "estimates IRT 3PL parameters, computes Cronbach alpha, "
        "point-biserial correlations, and effective range."
    ))
    cells.append(_code(
        "subprocess.check_call([sys.executable, 'run_discrimination_analysis.py',\n"
        "                       '--seed', '42', '--output-dir', 'analysis_output'])\n"
    ))

    # ── Results ──────────────────────────────────────────────────────
    cells.append(_md("## Step 4: Results"))
    cells.append(_code(
        "import json\nfrom pathlib import Path\n\n"
        "report = json.loads(Path('analysis_output/discrimination_report.json').read_text())\n"
        "ov = report['summary']['overall']\n\n"
        "print('=' * 50)\n"
        "print('PSYCHOMETRIC HEALTH SUMMARY')\n"
        "print('=' * 50)\n"
        "print(f\"Cronbach alpha:  {ov['mean_cronbach_alpha']:.4f}  \"\n"
        "      f\"{'PASS' if ov['alpha_pass'] else 'FAIL'} (target >0.75)\")\n"
        "print(f\"Point-biserial:  {ov['mean_point_biserial']:.4f}  \"\n"
        "      f\"{'PASS' if ov['rpb_pass'] else 'FAIL'} (target >0.30)\")\n"
        "print(f\"Effective range: {ov['mean_effective_range_pct']:.1f}%   \"\n"
        "      f\"{'PASS' if ov['er_pass'] else 'FAIL'} (target >70%)\")\n"
        "print(f\"Flagged items:   {ov['total_flagged_items']}\")\n\n"
        "print('\\nFaculty breakdown:')\n"
        "for fac, m in report['summary']['faculty_summary'].items():\n"
        "    print(f\"  {fac:22s}  alpha={m['alpha']:.3f}  rpb={m['rpb']:.3f}  \"\n"
        "          f\"ER={m['eff_range']:.0f}%  flagged={m['flagged']}\")\n\n"
        "print('\\nDifficulty curves (frontier):')\n"
        "for d, v in report['summary']['difficulty_curve_verdicts'].items():\n"
        "    print(f\"  D{d}: {v['observed']:.1%}  target {v['target']}  [{v['verdict']}]\")\n"
    ))

    # ── Figures ──────────────────────────────────────────────────────
    cells.append(_md("## Step 5: Visualizations"))
    cells.append(_code(
        "from IPython.display import Image, display\nfrom pathlib import Path\n\n"
        "fig_dir = Path('analysis_output/figures')\n"
        "for fig in sorted(fig_dir.glob('*.png')):\n"
        "    print(f'\\n--- {fig.stem} ---')\n"
        "    display(Image(filename=str(fig), width=800))\n"
    ))

    # ── Scoring tests ────────────────────────────────────────────────
    cells.append(_md("## Step 6: Scoring Module Validation (23 tests)"))
    cells.append(_code(
        "subprocess.check_call([sys.executable, '_test_scoring.py'])\n"
    ))

    # ── Audit ────────────────────────────────────────────────────────
    cells.append(_md("## Step 7: 11-Point Quality Audit"))
    cells.append(_code(
        "subprocess.check_call([sys.executable, '_audit.py'])\n"
    ))

    # ── Optional regeneration ────────────────────────────────────────
    cells.append(_md(
        "## Optional: Regenerate Items from Scratch\n\n"
        "Uncomment to regenerate all 1500 items (~2 min). "
        "The pre-generated dataset is loaded above."
    ))
    cells.append(_code(
        "# Uncomment to regenerate:\n"
        "# subprocess.check_call([sys.executable, 'run_cognex5.py',\n"
        "#                        '--n', '100', '--seed', '42'])\n"
    ))

    # ── Submission notes ─────────────────────────────────────────────
    cells.append(_md(
        "---\n"
        "## Submission Outputs\n\n"
        "| File | Description |\n"
        "|------|-------------|\n"
        "| `data/generated/fam_*.jsonl` | 1500-item evaluation dataset (5 faculties, 15 task families) |\n"
        "| `analysis_output/discrimination_report.json` | Full psychometric analysis report |\n"
        "| `analysis_output/figures/*.png` | 7 publication-quality visualizations |\n\n"
        "**Framework:** COGNEX-5 (Cognitive Orchestra for General Intelligence, "
        "Nexus Evaluation across Five Faculties)  \n"
        "**Scoring:** Hierarchical Cognitive Scoring Architecture (HCSA) - 5 levels  \n"
        "**Psychometrics:** IRT 3PL model, Cronbach alpha, point-biserial, effective range  \n"
    ))

    # ── Write notebook ───────────────────────────────────────────────
    nb = {
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.10.0"},
        },
        "nbformat": 4,
        "nbformat_minor": 4,
        "cells": cells,
    }

    nb_path = NOTEBOOK_PKG / "cognex5_notebook.ipynb"
    nb_path.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\n  Notebook: {nb_path}")
    print(f"  Total cells: {len(cells)}")


# ── Notebook cell helpers ────────────────────────────────────────────────

def _md(source: str) -> dict:
    return {"cell_type": "markdown", "metadata": {},
            "source": source.splitlines(keepends=True)}


def _code(source: str) -> dict:
    return {"cell_type": "code", "metadata": {}, "outputs": [],
            "execution_count": None,
            "source": source.splitlines(keepends=True)}


def _writefile_cell(rel_path: str, content: str) -> dict:
    """Create a %%writefile cell that writes a source file to disk."""
    lines = [f"%%writefile {rel_path}\n"] + content.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        lines[-1] += "\n"
    return {"cell_type": "code", "metadata": {}, "outputs": [],
            "execution_count": None, "source": lines}


# ── Main ─────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Package COGNEX-5 for Kaggle")
    parser.add_argument("--username", type=str, default="your-username",
                        help="Your Kaggle username (for dataset metadata)")
    args = parser.parse_args()

    create_dataset_package(args.username)
    create_notebook_package(args.username)

    print("\n" + "=" * 60)
    print("DONE! Two packages created:")
    print("=" * 60)
    print(f"\n  1. DATASET (upload as Kaggle Dataset):")
    print(f"     {DATASET_PKG}")
    print(f"     Contains: 5 JSONL files + calibration JSON + metadata")
    print(f"     -> kaggle.com/datasets/new  or  kaggle datasets create -p kaggle_dataset/")
    print(f"\n  2. NOTEBOOK (upload as Kaggle Notebook):")
    print(f"     {NOTEBOOK_PKG / 'cognex5_notebook.ipynb'}")
    print(f"     Contains: All source code embedded via %%writefile")
    print(f"     -> kaggle.com/code  ->  New Notebook  ->  File  ->  Import Notebook")
    print(f"     -> Then: Add Data  ->  search '{args.username}/cognex5-evaluation-dataset'")
    print(f"\n  The notebook writes all .py files to disk, then runs the pipeline.")
    print(f"  No code in the dataset. Clean separation.\n")


if __name__ == "__main__":
    main()
