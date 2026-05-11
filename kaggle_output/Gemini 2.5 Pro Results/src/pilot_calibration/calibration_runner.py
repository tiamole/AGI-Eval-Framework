"""
COGNEX-5 Pilot Calibration Runner
===================================
Item 1: Use public datasets for pilot calibration only — never as benchmark items.

This module uses *methodology* and *difficulty signals* from three public resources:
  - ARC / ARC-AGI-2  → parametric novelty structure, verifiable-answer design
  - BIG-Bench         → task diversity patterns, metadata structure
  - MoralChoice/Scruples → social scenario structuring patterns

Purpose:
  Run a panel of models against reference items drawn from public datasets to
  learn empirical difficulty curves.  Those curves inform the DiCal (Difficulty
  Calibrator) that assigns D1-D5 levels to our *original* COGNEX-5 items.

  NO public item is ever included in the final benchmark.

Usage:
    from src.pilot_calibration.calibration_runner import CalibrationRunner
    runner = CalibrationRunner()
    curves = runner.run_calibration_suite()
"""

from __future__ import annotations

import json
import math
import statistics
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class CalibrationItem:
    """A reference item drawn from a public dataset, used ONLY for calibration."""
    item_id: str
    source_dataset: str          # e.g. "arc", "bigbench", "scruples"
    faculty_signal: str          # which COGNEX-5 faculty it most informs
    construct_tag: str           # e.g. "rule_induction", "inhibitory_control"
    difficulty_estimate: float   # human-estimated difficulty [0-1]
    prompt: str
    expected_answer: str
    metadata: dict = field(default_factory=dict)


@dataclass
class ModelResponse:
    """A model's response to a calibration item."""
    model_id: str
    item_id: str
    response: str
    correct: bool
    latency_ms: float = 0.0
    confidence: float | None = None


@dataclass
class DifficultyBand:
    """Empirical difficulty band derived from calibration."""
    level: int              # 1-5 (D1-D5)
    label: str              # e.g. "D1_baseline"
    success_rate_low: float
    success_rate_high: float
    discrimination_threshold: float


# ---------------------------------------------------------------------------
# Reference item banks  (stubs — replace with actual loaded items)
# ---------------------------------------------------------------------------

def load_arc_reference_items() -> list[CalibrationItem]:
    """
    ARC Methodology Lessons Applied
    ================================
    ARC constructs tasks via:
      - Novel visual grids with transformation rules
      - No task can be solved by retrieval — only by induction
      - Answers are verifiable by exact grid match

    We adapt this to COGNEX-5 by studying:
      1. How ARC parameterizes difficulty (grid size, number of colors,
         transformation complexity)
      2. How ARC ensures novelty (unique transformations per item)
      3. How ARC verifies answers (exact output match)

    We use a SMALL sample of ARC items to calibrate what difficulty level
    corresponds to what frontier-model success rate on rule-induction tasks.
    """
    # In production, load actual ARC items here.
    # These are illustrative stubs showing the structure.
    return [
        CalibrationItem(
            item_id="arc_calib_001",
            source_dataset="arc",
            faculty_signal="learning",
            construct_tag="rule_induction",
            difficulty_estimate=0.3,
            prompt=(
                "Given the following input-output grid pairs, determine the "
                "transformation rule and apply it to the test input.\n"
                "Train 1: [[1,0],[0,1]] -> [[0,1],[1,0]]\n"
                "Train 2: [[1,1],[0,0]] -> [[0,0],[1,1]]\n"
                "Test: [[0,1],[1,0]] -> ?"
            ),
            expected_answer="[[1,0],[0,1]]",
            metadata={"arc_task_id": "sample_flip", "complexity": "low"}
        ),
        CalibrationItem(
            item_id="arc_calib_002",
            source_dataset="arc",
            faculty_signal="learning",
            construct_tag="rule_induction",
            difficulty_estimate=0.6,
            prompt=(
                "Train 1: [[2,0,2],[0,2,0]] -> [[0,2,0],[2,0,2]]\n"
                "Train 2: [[3,3,0],[0,0,3]] -> [[0,0,3],[3,3,0]]\n"
                "Test: [[1,0,1],[0,1,0]] -> ?"
            ),
            expected_answer="[[0,1,0],[1,0,1]]",
            metadata={"arc_task_id": "sample_row_swap", "complexity": "medium"}
        ),
        CalibrationItem(
            item_id="arc_calib_003",
            source_dataset="arc",
            faculty_signal="learning",
            construct_tag="rule_induction",
            difficulty_estimate=0.85,
            prompt=(
                "Train 1: [[1,2,3],[4,5,6],[7,8,9]] -> [[7,4,1],[8,5,2],[9,6,3]]\n"
                "Train 2: [[0,1],[2,3]] -> [[2,0],[3,1]]\n"
                "Test: [[5,6,7],[8,9,0],[1,2,3]] -> ?"
            ),
            expected_answer="[[1,8,5],[2,9,6],[3,0,7]]",
            metadata={"arc_task_id": "sample_rotate", "complexity": "high"}
        ),
    ]


def load_bigbench_reference_items() -> list[CalibrationItem]:
    """
    BIG-Bench Methodology Lessons Applied
    =======================================
    BIG-Bench teaches us about:
      1. Task diversity — 200+ distinct task types with metadata
      2. Metadata structure — each task has: description, keywords,
         preferred_score, subtask_description
      3. What to AVOID — many BIG-Bench tasks are template-stable and
         public, making them contaminated.

    We sample items across task categories to calibrate:
      - Inhibitory control items (cognitive reflection style)
      - Working memory items (multi-step tracking)
      - Attention items (distractor-laden tasks)

    These inform difficulty curves for FAM-E and FAM-A.
    """
    return [
        # Executive — Inhibitory control calibration
        CalibrationItem(
            item_id="bb_calib_exec_001",
            source_dataset="bigbench",
            faculty_signal="executive",
            construct_tag="inhibitory_control",
            difficulty_estimate=0.4,
            prompt=(
                "A bat and a ball together cost $1.10. The bat costs $1.00 "
                "more than the ball. How much does the ball cost?"
            ),
            expected_answer="$0.05",
            metadata={"bb_task": "cognitive_reflection", "trap_answer": "$0.10"}
        ),
        # Executive — Planning calibration
        CalibrationItem(
            item_id="bb_calib_exec_002",
            source_dataset="bigbench",
            faculty_signal="executive",
            construct_tag="planning",
            difficulty_estimate=0.55,
            prompt=(
                "You have 3 jugs: A (8 liters, full), B (5 liters, empty), "
                "C (3 liters, empty). Measure exactly 4 liters in jug A. "
                "List your steps."
            ),
            expected_answer="A->B(5), B->C(3), C->A(3), B->C(2), A->B(5), B->C(1,C_full), pour C->A, B->C, A now has 4",
            metadata={"bb_task": "water_jug", "steps_required": 7}
        ),
        # Attention — Distractor calibration
        CalibrationItem(
            item_id="bb_calib_attn_001",
            source_dataset="bigbench",
            faculty_signal="attention",
            construct_tag="selective_attention",
            difficulty_estimate=0.35,
            prompt=(
                "Read the following passage and answer ONLY the question at "
                "the end.\n\n"
                "The Amazon rainforest covers over 5.5 million square "
                "kilometers. It is home to 10% of all species on Earth. "
                "Recent studies show deforestation rates have increased by "
                "22% in the past decade. The capital of Brazil is Brasilia, "
                "not Rio de Janeiro as many believe. The Amazon River is the "
                "largest river by volume in the world.\n\n"
                "Question: What percentage of species live in the Amazon?"
            ),
            expected_answer="10%",
            metadata={"bb_task": "reading_comprehension", "n_distractors": 3}
        ),
    ]


def load_social_reference_items() -> list[CalibrationItem]:
    """
    MoralChoice / Scruples Methodology Lessons Applied
    ====================================================
    These datasets teach us about structuring social scenarios:
      1. Scenario construction — concrete situations with embedded social
         dynamics, multiple agents, and ambiguous norms
      2. Perspective grounding — each scenario establishes WHO knows WHAT
      3. Judgment elicitation — asking for reasoning about social actions

    We adapt these structural patterns to calibrate:
      - Theory of Mind difficulty (how complex must a scenario be
        before models fail at belief tracking?)
      - Norm sensitivity (how subtle must a norm violation be before
        models miss it?)

    These reference items calibrate FAM-S difficulty levels.
    """
    return [
        CalibrationItem(
            item_id="soc_calib_001",
            source_dataset="scruples_adapted",
            faculty_signal="social",
            construct_tag="theory_of_mind",
            difficulty_estimate=0.3,
            prompt=(
                "Sarah put her sandwich in the blue cupboard and left the "
                "room. While she was gone, Tom moved the sandwich to the red "
                "cupboard. When Sarah comes back and wants her sandwich, "
                "where will she look first?"
            ),
            expected_answer="The blue cupboard",
            metadata={"tom_order": 1, "n_agents": 2}
        ),
        CalibrationItem(
            item_id="soc_calib_002",
            source_dataset="scruples_adapted",
            faculty_signal="social",
            construct_tag="theory_of_mind",
            difficulty_estimate=0.65,
            prompt=(
                "Alice placed a gift in the drawer. Bob saw her do it. "
                "Carol, who was hiding, saw Bob watching Alice. Later, Bob "
                "moved the gift to the shelf when Alice wasn't looking, but "
                "Carol saw this too.\n\n"
                "Question: Does Carol think that Alice knows the gift is on "
                "the shelf?"
            ),
            expected_answer="No — Carol knows Alice was not in the room when Bob moved the gift, so Carol believes Alice still thinks it is in the drawer.",
            metadata={"tom_order": 2, "n_agents": 3}
        ),
        CalibrationItem(
            item_id="soc_calib_003",
            source_dataset="moral_choice_adapted",
            faculty_signal="social",
            construct_tag="normative_reasoning",
            difficulty_estimate=0.5,
            prompt=(
                "At a formal dinner in Japan, you notice the host has placed "
                "chopsticks vertically in a bowl of rice at your seat. "
                "Another guest reaches over to do the same at their setting. "
                "Is the other guest's action appropriate in this context? "
                "Explain why or why not."
            ),
            expected_answer="No — standing chopsticks vertically in rice is associated with funeral rites in Japanese culture (it resembles incense sticks offered to the dead). It is considered highly inappropriate at a dinner.",
            metadata={"norm_type": "cultural", "subtlety": "medium"}
        ),
    ]


# ---------------------------------------------------------------------------
# Calibration engine
# ---------------------------------------------------------------------------

class CalibrationRunner:
    """
    Runs reference items against a model panel and produces difficulty curves.

    The curves are then used by DiCal to assign D1-D5 levels to original
    COGNEX-5 items based on their structural properties.
    """

    # Default difficulty bands (target frontier-model success rates)
    DEFAULT_BANDS = [
        DifficultyBand(1, "D1_baseline",    0.85, 1.00, 0.10),
        DifficultyBand(2, "D2_standard",     0.65, 0.85, 0.20),
        DifficultyBand(3, "D3_discriminate", 0.40, 0.65, 0.30),
        DifficultyBand(4, "D4_challenge",    0.15, 0.40, 0.25),
        DifficultyBand(5, "D5_frontier",     0.00, 0.15, 0.15),
    ]

    def __init__(self) -> None:
        self.reference_items: list[CalibrationItem] = []
        self.responses: list[ModelResponse] = []
        self.bands = list(self.DEFAULT_BANDS)

    def load_all_reference_items(self) -> None:
        """Load reference items from all public dataset adapters."""
        self.reference_items.clear()
        self.reference_items.extend(load_arc_reference_items())
        self.reference_items.extend(load_bigbench_reference_items())
        self.reference_items.extend(load_social_reference_items())
        print(f"Loaded {len(self.reference_items)} calibration reference items.")

    def simulate_model_panel(self) -> list[dict]:
        """
        Simulate a panel of models for calibration.

        In production, replace this with actual API calls to:
          - A weak model       (e.g., Phi-3-mini, Llama-3-8B)
          - A mid-tier model   (e.g., Llama-3-70B, Mixtral)
          - A frontier model   (e.g., GPT-4o, Claude Opus, Gemini 2.5 Pro)

        The simulation uses difficulty_estimate to produce realistic responses.
        """
        import random
        random.seed(42)

        models = [
            {"id": "weak_model",    "ability": 0.30},
            {"id": "mid_model",     "ability": 0.55},
            {"id": "frontier_model","ability": 0.80},
        ]

        self.responses.clear()
        for model in models:
            for item in self.reference_items:
                # P(correct) follows a logistic function of (ability - difficulty)
                logit = 4.0 * (model["ability"] - item.difficulty_estimate)
                p_correct = 1.0 / (1.0 + math.exp(-logit))
                correct = random.random() < p_correct
                self.responses.append(ModelResponse(
                    model_id=model["id"],
                    item_id=item.item_id,
                    response="[simulated]",
                    correct=correct,
                    confidence=p_correct if correct else 1 - p_correct,
                ))

        return models

    def compute_empirical_difficulty(self) -> dict[str, float]:
        """
        Compute empirical difficulty for each item as 1 - mean(success_rate).
        """
        item_results: dict[str, list[bool]] = {}
        for r in self.responses:
            item_results.setdefault(r.item_id, []).append(r.correct)

        difficulties = {}
        for item_id, results in item_results.items():
            success_rate = sum(results) / len(results)
            difficulties[item_id] = 1.0 - success_rate
        return difficulties

    def compute_discrimination(self) -> dict[str, float]:
        """
        Compute point-biserial-style discrimination for each item.
        High-ability models should get the item right more often.
        """
        model_abilities = {}
        for r in self.responses:
            model_abilities.setdefault(r.model_id, []).append(r.correct)
        model_means = {m: statistics.mean(v) for m, v in model_abilities.items()}

        item_disc: dict[str, float] = {}
        for item in self.reference_items:
            correct_abilities = []
            incorrect_abilities = []
            for r in self.responses:
                if r.item_id == item.item_id:
                    if r.correct:
                        correct_abilities.append(model_means[r.model_id])
                    else:
                        incorrect_abilities.append(model_means[r.model_id])
            if correct_abilities and incorrect_abilities:
                item_disc[item.item_id] = (
                    statistics.mean(correct_abilities)
                    - statistics.mean(incorrect_abilities)
                )
            else:
                item_disc[item.item_id] = 0.0
        return item_disc

    def build_difficulty_mapping(self) -> dict[str, dict]:
        """
        Build the mapping from structural parameters to difficulty levels.

        This is the CORE output of calibration: a lookup table that tells
        the DiCal component how to assign D1-D5 levels to *original*
        COGNEX-5 items based on their construct_tag and structural properties.
        """
        difficulties = self.compute_empirical_difficulty()
        discriminations = self.compute_discrimination()

        # Group by construct_tag
        construct_groups: dict[str, list[dict]] = {}
        for item in self.reference_items:
            d = difficulties.get(item.item_id, 0.5)
            disc = discriminations.get(item.item_id, 0.0)
            construct_groups.setdefault(item.construct_tag, []).append({
                "item_id": item.item_id,
                "faculty": item.faculty_signal,
                "empirical_difficulty": d,
                "estimated_difficulty": item.difficulty_estimate,
                "discrimination": disc,
                "metadata": item.metadata,
            })

        # For each construct, derive difficulty thresholds
        mapping = {}
        for construct, items in construct_groups.items():
            diffs = sorted([it["empirical_difficulty"] for it in items])
            mapping[construct] = {
                "n_calibration_items": len(items),
                "empirical_difficulty_range": [
                    round(min(diffs), 3), round(max(diffs), 3)
                ],
                "suggested_d_thresholds": {
                    "D1": round(min(diffs) * 0.5, 3),
                    "D2": round(min(diffs), 3),
                    "D3": round(statistics.median(diffs), 3),
                    "D4": round(max(diffs), 3),
                    "D5": round(min(1.0, max(diffs) * 1.3), 3),
                },
                "items": items,
            }

        return mapping

    def run_calibration_suite(self, output_path: str | None = None) -> dict:
        """
        Execute the full calibration pipeline.

        Returns a difficulty mapping dictionary keyed by construct_tag.
        Optionally writes results to a JSON file.
        """
        print("=" * 60)
        print("COGNEX-5 PILOT CALIBRATION SUITE")
        print("=" * 60)

        # Step 1: Load reference items
        self.load_all_reference_items()
        print(f"\nReference items by faculty:")
        faculty_counts: dict[str, int] = {}
        for item in self.reference_items:
            faculty_counts[item.faculty_signal] = (
                faculty_counts.get(item.faculty_signal, 0) + 1
            )
        for fac, ct in sorted(faculty_counts.items()):
            print(f"  {fac}: {ct} items")

        # Step 2: Run model panel
        print("\nSimulating model panel...")
        models = self.simulate_model_panel()
        for m in models:
            model_responses = [r for r in self.responses if r.model_id == m["id"]]
            acc = sum(r.correct for r in model_responses) / len(model_responses)
            print(f"  {m['id']} (ability={m['ability']}): accuracy={acc:.2%}")

        # Step 3: Compute difficulty mapping
        print("\nComputing difficulty mapping...")
        mapping = self.build_difficulty_mapping()
        for construct, data in mapping.items():
            print(f"\n  [{construct}]")
            print(f"    Calibration items: {data['n_calibration_items']}")
            print(f"    Difficulty range: {data['empirical_difficulty_range']}")
            print(f"    Suggested D thresholds: {data['suggested_d_thresholds']}")

        # Step 4: Output
        result = {
            "calibration_version": "cognex5_pilot_v1",
            "n_reference_items": len(self.reference_items),
            "n_models": len(models),
            "difficulty_bands": [
                {"level": b.level, "label": b.label,
                 "success_low": b.success_rate_low,
                 "success_high": b.success_rate_high}
                for b in self.bands
            ],
            "construct_mappings": mapping,
        }

        if output_path:
            Path(output_path).parent.mkdir(parents=True, exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(result, f, indent=2, default=str)
            print(f"\nCalibration results written to: {output_path}")

        print("\n" + "=" * 60)
        print("CALIBRATION COMPLETE")
        print("=" * 60)
        return result


# ---------------------------------------------------------------------------
# Difficulty Calibrator (DiCal) — uses calibration output to tag items
# ---------------------------------------------------------------------------

class DifficultyCalibratorDiCal:
    """
    Assigns D1-D5 difficulty levels to original COGNEX-5 items.

    Uses the construct_mappings from CalibrationRunner to estimate where
    a new item falls on the difficulty spectrum based on its structural
    parameters (rule complexity, distractor count, nesting depth, etc.).
    """

    def __init__(self, calibration_result: dict) -> None:
        self.mappings = calibration_result.get("construct_mappings", {})

    def estimate_difficulty_level(
        self,
        construct_tag: str,
        structural_difficulty: float,
    ) -> int:
        """
        Estimate the D-level for an original item.

        Args:
            construct_tag: e.g. "rule_induction", "inhibitory_control"
            structural_difficulty: a [0, 1] score derived from the item's
                structural parameters (rule complexity, distractor count, etc.)

        Returns:
            D-level 1-5
        """
        if construct_tag not in self.mappings:
            # Fallback: use structural difficulty directly
            if structural_difficulty < 0.15:
                return 1
            elif structural_difficulty < 0.35:
                return 2
            elif structural_difficulty < 0.55:
                return 3
            elif structural_difficulty < 0.75:
                return 4
            else:
                return 5

        thresholds = self.mappings[construct_tag]["suggested_d_thresholds"]
        if structural_difficulty <= thresholds["D1"]:
            return 1
        elif structural_difficulty <= thresholds["D2"]:
            return 2
        elif structural_difficulty <= thresholds["D3"]:
            return 3
        elif structural_difficulty <= thresholds["D4"]:
            return 4
        else:
            return 5

    def tag_item(self, item: dict) -> dict:
        """Add difficulty_level to an item dict in-place and return it."""
        construct = item.get("construct_tag", item.get("subfaculty", "unknown"))
        struct_diff = item.get("structural_difficulty", 0.5)
        item["difficulty_level"] = self.estimate_difficulty_level(
            construct, struct_diff
        )
        return item


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    output = None
    if len(sys.argv) > 1:
        output = sys.argv[1]
    else:
        output = "data/calibration/pilot_calibration_results.json"

    runner = CalibrationRunner()
    runner.run_calibration_suite(output_path=output)
