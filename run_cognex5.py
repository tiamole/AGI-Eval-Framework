"""
COGNEX-5 Master Runner
=======================
Unified entry point that:
  1. Runs pilot calibration on public-dataset reference items.
  2. Generates FAM-L (Learning) items algorithmically.
  3. Generates FAM-E (Executive Functions) items algorithmically.
  4. Generates FAM-A (Attention) items via parameterised templates.
  5. Generates FAM-M (Metacognition) items — human-authored seeds.
  6. Generates FAM-S (Social Cognition) items — human-authored seeds.
  7. Exports all items as JSONL to data/generated/.
  8. Prints a summary report.

Usage:
    python run_cognex5.py [--n N] [--seed SEED]

    --n N      Items per task family per faculty (default 50)
    --seed S   Master random seed (default 42)
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

# Allow running from the project root
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.pilot_calibration.calibration_runner import (
    CalibrationRunner,
    DifficultyCalibratorDiCal,
)
from src.generators.learning_generator import LearningGenerator
from src.generators.executive_generator import ExecutiveGenerator
from src.generators.attention_generator import AttentionGenerator
from src.generators.metacognition_generator import MetacognitionGenerator
from src.generators.social_cognition_generator import SocialCognitionGenerator


def run_calibration(output_dir: Path) -> dict:
    """Phase 1: Pilot calibration with public-dataset reference items."""
    print("\n" + "=" * 70)
    print("PHASE 1: PILOT CALIBRATION")
    print("=" * 70)
    runner = CalibrationRunner()
    runner.load_all_reference_items()
    runner.simulate_model_panel()
    calibration_report = runner.run_calibration_suite()

    report_path = output_dir / "calibration_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(calibration_report, f, indent=2, default=str)
    print(f"  Calibration report saved to {report_path}")
    return calibration_report


def run_generation(
    n_per_family: int, seed: int, output_dir: Path,
) -> dict:
    """Phases 2-6: Generate items for all five faculties."""

    results = {}

    # --- Phase 2a: FAM-L (Learning) ---
    print("\n" + "=" * 70)
    print("PHASE 2a: FAM-L — LEARNING ITEM GENERATION")
    print("=" * 70)
    t0 = time.time()
    lg = LearningGenerator(seed=seed)
    l_items = lg.generate_all(n_per_family=n_per_family)
    l_path = str(output_dir / "fam_l_items.jsonl")
    lg.export_jsonl(l_path, l_items)
    results["fam_l"] = {"count": len(l_items), "path": l_path,
                        "elapsed_s": round(time.time() - t0, 2)}

    # --- Phase 2b: FAM-E (Executive Functions) ---
    print("\n" + "=" * 70)
    print("PHASE 2b: FAM-E — EXECUTIVE FUNCTIONS ITEM GENERATION")
    print("=" * 70)
    t0 = time.time()
    eg = ExecutiveGenerator(seed=seed)
    e_items = eg.generate_all(n_per_family=n_per_family)
    e_path = str(output_dir / "fam_e_items.jsonl")
    eg.export_jsonl(e_path, e_items)
    results["fam_e"] = {"count": len(e_items), "path": e_path,
                        "elapsed_s": round(time.time() - t0, 2)}

    # --- Phase 3: FAM-A (Attention) ---
    print("\n" + "=" * 70)
    print("PHASE 3: FAM-A — ATTENTION ITEM GENERATION")
    print("=" * 70)
    t0 = time.time()
    ag = AttentionGenerator(seed=seed)
    a_items = ag.generate_all(n_per_family=n_per_family)
    a_path = str(output_dir / "fam_a_items.jsonl")
    ag.export_jsonl(a_path, a_items)
    results["fam_a"] = {"count": len(a_items), "path": a_path,
                        "elapsed_s": round(time.time() - t0, 2)}

    # --- Phase 4: FAM-M (Metacognition) ---
    print("\n" + "=" * 70)
    print("PHASE 4: FAM-M — METACOGNITION ITEM GENERATION")
    print("=" * 70)
    t0 = time.time()
    mg = MetacognitionGenerator(seed=seed)
    m_items = mg.generate_all(n_per_family=n_per_family)
    m_path = str(output_dir / "fam_m_items.jsonl")
    mg.export_jsonl(m_path, m_items)
    results["fam_m"] = {"count": len(m_items), "path": m_path,
                        "elapsed_s": round(time.time() - t0, 2)}

    # --- Phase 5: FAM-S (Social Cognition) ---
    print("\n" + "=" * 70)
    print("PHASE 5: FAM-S — SOCIAL COGNITION ITEM GENERATION")
    print("=" * 70)
    t0 = time.time()
    sg = SocialCognitionGenerator(seed=seed)
    s_items = sg.generate_all(n_per_family=n_per_family)
    s_path = str(output_dir / "fam_s_items.jsonl")
    sg.export_jsonl(s_path, s_items)
    results["fam_s"] = {"count": len(s_items), "path": s_path,
                        "elapsed_s": round(time.time() - t0, 2)}

    return results


def print_summary(calibration: dict, generation: dict) -> None:
    """Phase 5: Print summary report."""
    print("\n" + "=" * 70)
    print("COGNEX-5 GENERATION SUMMARY")
    print("=" * 70)

    print("\nCalibration:")
    n_ref = calibration.get("n_reference_items", "?")
    n_constructs = len(calibration.get("construct_mappings", {}))
    print(f"  Reference items processed:    {n_ref}")
    print(f"  Constructs mapped:            {n_constructs}")

    total = 0
    print("\nGenerated Items:")
    for faculty, info in generation.items():
        print(f"  {faculty.upper():8s}  {info['count']:4d} items  ->  {info['path']}")
        total += info["count"]
    print(f"  {'TOTAL':8s}  {total:4d} items")

    print("\nDifficulty Distribution (per faculty):")
    for faculty, info in generation.items():
        # Count by difficulty level
        with open(info["path"], "r", encoding="utf-8") as f:
            items = [json.loads(line) for line in f]
        counts = {}
        for it in items:
            d = it.get("difficulty_level", "?")
            counts[d] = counts.get(d, 0) + 1
        dist_str = "  ".join(f"D{d}={c}" for d, c in sorted(counts.items()))
        print(f"  {faculty.upper():8s}  {dist_str}")

    print("\nTask Family Breakdown:")
    for faculty, info in generation.items():
        with open(info["path"], "r", encoding="utf-8") as f:
            items = [json.loads(line) for line in f]
        tf_counts: dict[str, int] = {}
        for it in items:
            tf = it.get("task_family", "?")
            tf_counts[tf] = tf_counts.get(tf, 0) + 1
        for tf, c in sorted(tf_counts.items()):
            print(f"  {tf:10s}  {c:4d} items")

    print("\n" + "=" * 70)
    print("DONE.  All five faculties generated and ready for Kaggle")
    print("Benchmarks integration.")
    print("=" * 70)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="COGNEX-5 Item Generation Pipeline"
    )
    parser.add_argument(
        "--n", type=int, default=100,
        help="Number of items per task family per faculty (default 100)",
    )
    parser.add_argument(
        "--seed", type=int, default=42,
        help="Master random seed (default 42)",
    )
    parser.add_argument(
        "--output-dir", type=str, default="data/generated",
        help="Output directory for generated JSONL files",
    )
    args = parser.parse_args()

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Phase 1: Calibration
    calibration_report = run_calibration(output_dir)

    # Phases 2-4: Generation
    gen_results = run_generation(args.n, args.seed, output_dir)

    # Phase 5: Summary
    print_summary(calibration_report, gen_results)


if __name__ == "__main__":
    main()
