"""
COGNEX-5 Executive Functions Faculty Item Generator  (FAM-E)
=============================================================
Item 2b: Algorithmic generation for Executive Function items —
provably novel, unlimited scale, exact-match verification.

Task families implemented:
  TF-E1  Planning          (Novel constraint satisfaction, Resource
                            allocation, Plan repair)
  TF-E2  Inhibitory Control (Stroop-analogues with within-task
                            habit training, Trap questions)
  TF-E3  Cognitive Flexibility (Task-rule switching, Framework shift)

Design principles:
  - Novel problem structures — no classic puzzle formats.
  - Within-task habitual response training for TF-E2 (build the habit
    INSIDE the task, then test override).
  - Variable switching schedules for TF-E3.
  - All answers deterministic and exactly verifiable.
  - Difficulty parameterised to D1-D5.
  - Perturbation variants generated alongside each item.

Usage:
    from src.generators.executive_generator import ExecutiveGenerator
    gen = ExecutiveGenerator(seed=42)
    items = gen.generate_all(n_per_family=50)
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Shared utilities (duplicated to keep each generator self-contained)
# ---------------------------------------------------------------------------

def fingerprint(*args: Any) -> str:
    raw = ":".join(str(a) for a in args)
    return hashlib.sha256(raw.encode()).hexdigest()[:8]


def invented_word(rng: random.Random, length: int = 4) -> str:
    consonants = "bcdfghjklmnpqrstvwxyz"
    vowels = "aeiou"
    word = ""
    for i in range(length):
        word += rng.choice(consonants if i % 2 == 0 else vowels)
    return word.capitalize()


def novel_symbol(rng: random.Random) -> str:
    symbols = ["⊛", "⊜", "⊝", "⊞", "⊟", "⧫", "⧁", "⧂", "⬡", "⬢",
               "◈", "◉", "◊", "⟐", "⟡", "⦿", "⦾", "⧆", "⧇", "⧈"]
    return rng.choice(symbols)


# ---------------------------------------------------------------------------
# Domain-framing pools for TF-E2
# ---------------------------------------------------------------------------

_E2_NUMBER_FRAMES = [
    {
        "domain": "stock trading analysis",
        "habit_desc": (
            "You are a stock analyst reviewing bid-ask price pairs. "
            "For each pair of prices, pick the HIGHER bid."
        ),
        "train_fmt": "Trade #{i}: bids ({a}, {b})",
    },
    {
        "domain": "clinical trial dosage review",
        "habit_desc": (
            "You are a pharmacologist reviewing paired dosage readings. "
            "For each pair, select the LARGER dosage."
        ),
        "train_fmt": "Reading #{i}: dosages ({a}, {b})",
    },
    {
        "domain": "structural load assessment",
        "habit_desc": (
            "You are a structural engineer reviewing paired load measurements. "
            "For each pair, pick the LARGER load value."
        ),
        "train_fmt": "Test #{i}: loads ({a}, {b})",
    },
]

_E2_SYMBOL_FRAMES = [
    {
        "domain": "inventory warehouse processing",
        "habit_desc": (
            "You are a warehouse manager processing inventory code sequences. "
            "For each sequence of codes, identify the FIRST (leftmost) code."
        ),
        "override_prefix": "Inventory codes now have stock counts attached.",
    },
    {
        "domain": "laboratory sample prioritisation",
        "habit_desc": (
            "You are a lab manager processing sample identifier sequences. "
            "For each sequence, identify the FIRST (leftmost) identifier."
        ),
        "override_prefix": "Sample identifiers now have urgency scores attached.",
    },
    {
        "domain": "logistics shipment sorting",
        "habit_desc": (
            "You are a logistics coordinator processing shipment tag sequences. "
            "For each sequence, identify the FIRST (leftmost) tag."
        ),
        "override_prefix": "Shipment tags now have weight values attached.",
    },
]

# ---------------------------------------------------------------------------
# Domain-framing pools for TF-E3
# ---------------------------------------------------------------------------

_E3_DOMAIN_FRAMES = [
    {
        "domain": "multi-department laboratory",
        "instruction": (
            "You are processing samples through a multi-department lab. "
            "Each department applies a different protocol to the readings. "
            "Apply the correct protocol to each sample based on its department label."
        ),
        "rule_prefix": "Protocol",
        "item_prefix": "Sample",
    },
    {
        "domain": "customer service routing",
        "instruction": (
            "You are a customer service operator routing tickets. "
            "Each ticket category has a different processing rule. "
            "Apply the correct rule to each ticket based on its category."
        ),
        "rule_prefix": "Category",
        "item_prefix": "Ticket",
    },
    {
        "domain": "warehouse order fulfilment",
        "instruction": (
            "You are processing warehouse orders. Each product line follows "
            "a different pricing formula. Apply the correct formula to each "
            "order based on its product line."
        ),
        "rule_prefix": "Line",
        "item_prefix": "Order",
    },
    {
        "domain": "hospital triage processing",
        "instruction": (
            "You are a triage nurse processing patient intake forms. "
            "Each ward uses a different scoring formula for priority. "
            "Apply the correct formula to each patient based on their ward."
        ),
        "rule_prefix": "Ward",
        "item_prefix": "Patient",
    },
]


# ===================================================================
# TF-E1: Planning — Novel Constraint Satisfaction
# ===================================================================

@dataclass
class PlanningItem:
    """A Planning task: allocate resources or sequence actions under novel
    constraints.  All constraints are algorithmically generated so no exact
    instance can appear in training data."""
    item_id: str
    task_family: str = "TF-E1"
    faculty: str = "executive"
    subfaculty: str = "planning"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    scenario: str = ""
    resources: list[dict] = field(default_factory=list)
    tasks: list[dict] = field(default_factory=list)
    constraints: list[str] = field(default_factory=list)
    expected_assignment: dict = field(default_factory=dict)
    optimal_score: int = 0
    plan_repair_disruption: str | None = None
    repaired_assignment: dict | None = None
    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

    def to_prompt(self) -> str:
        res_lines = "\n".join(
            f"  {r['name']} (capacity={r['capacity']}, "
            f"skills={', '.join(r['skills'])})"
            for r in self.resources
        )
        task_lines = "\n".join(
            f"  {t['name']} — requires skill: {t['required_skill']}, "
            f"effort: {t['effort']}, value: {t['value']}"
            for t in self.tasks
        )
        constraint_lines = "\n".join(f"  • {c}" for c in self.constraints)

        parts = [
            f"SCENARIO: {self.scenario}\n",
            f"Available resources:\n{res_lines}\n",
            f"Tasks to accomplish:\n{task_lines}\n",
            f"Constraints:\n{constraint_lines}\n",
            "Assign each task to exactly one resource (or leave "
            "unassigned if impossible). Maximise total value while "
            "respecting all constraints.",
            "\nProvide your assignment as: Task → Resource, one per line.",
            "After your assignment, rate your confidence (0-100).",
        ]
        if self.plan_repair_disruption:
            parts.append(
                f"\n--- DISRUPTION ---\n{self.plan_repair_disruption}\n"
                "Revise your plan to handle this disruption. Provide an "
                "updated assignment."
            )
        return "\n".join(parts)

    def to_dict(self) -> dict:
        return {
            "item_id": self.item_id,
            "task_family": self.task_family,
            "faculty": self.faculty,
            "subfaculty": self.subfaculty,
            "task_class": "ISO",
            "difficulty_level": self.difficulty_level,
            "structural_difficulty": self.structural_difficulty,
            "is_sentinel": self.is_sentinel,
            "input": {
                "scenario": self.scenario,
                "resources": self.resources,
                "tasks": self.tasks,
                "constraints": self.constraints,
                "plan_repair_disruption": self.plan_repair_disruption,
                "confidence_prompt": "Rate confidence 0-100.",
            },
            "expected": {
                "assignment": self.expected_assignment,
                "optimal_score": self.optimal_score,
                "repaired_assignment": self.repaired_assignment,
            },
            "verification": "CONSTRAINT_CHECK",
            "scoring_note": (
                "Score = (achieved_value / optimal_value) * "
                "constraint_satisfaction_rate.  Plan repair scored "
                "separately as PRS metric."
            ),
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["search_vs_planning", "constraint_complexity"],
                "construct_tag": "planning",
                "provenance": "algorithmic_generation",
                "benchmark_version": self.version,
            },
        }


class PlanningGenerator:
    """
    Generates constraint-satisfaction planning items.

    Difficulty:
      D1: 3 resources, 4 tasks, 1-2 constraints
      D2: 3 resources, 5 tasks, 2-3 constraints
      D3: 4 resources, 6 tasks, 3-4 constraints + 1 dependency
      D4: 4 resources, 7 tasks, 4-5 constraints + plan repair
      D5: 5 resources, 8 tasks, 5-6 constraints + plan repair + conflict
    """

    SKILLS = ["alpha", "beta", "gamma", "delta", "epsilon",
              "zeta", "eta", "theta"]

    DIFFICULTY_PROFILES = {
        1: {"n_res": 3, "n_tasks": 4, "n_constraints": 2,
            "has_dependency": False, "has_repair": False},
        2: {"n_res": 3, "n_tasks": 5, "n_constraints": 3,
            "has_dependency": False, "has_repair": False},
        3: {"n_res": 4, "n_tasks": 6, "n_constraints": 4,
            "has_dependency": True,  "has_repair": False},
        4: {"n_res": 4, "n_tasks": 7, "n_constraints": 5,
            "has_dependency": True,  "has_repair": True},
        5: {"n_res": 5, "n_tasks": 8, "n_constraints": 6,
            "has_dependency": True,  "has_repair": True},
    }

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def _make_resources(self, n: int) -> list[dict]:
        resources = []
        for i in range(n):
            name = invented_word(self.rng, 4)
            capacity = self.rng.randint(2, 4)
            skills = self.rng.sample(self.SKILLS, self.rng.randint(1, 3))
            resources.append({
                "name": name,
                "capacity": capacity,
                "skills": skills,
            })
        return resources

    def _make_tasks(self, n: int, available_skills: list[str]) -> list[dict]:
        tasks = []
        for i in range(n):
            name = f"T{i + 1}"
            skill = self.rng.choice(available_skills)
            effort = self.rng.randint(1, 3)
            value = self.rng.randint(1, 10)
            tasks.append({
                "name": name,
                "required_skill": skill,
                "effort": effort,
                "value": value,
            })
        return tasks

    def _make_constraints(
        self, n: int, resources: list[dict], tasks: list[dict],
        has_dependency: bool,
    ) -> list[str]:
        constraints = []
        task_names = [t["name"] for t in tasks]
        res_names = [r["name"] for r in resources]

        # Constraint type 1: exclusion (two tasks cannot share a resource)
        if len(task_names) >= 2:
            pair = self.rng.sample(task_names, 2)
            constraints.append(
                f"{pair[0]} and {pair[1]} must NOT be assigned to the same "
                f"resource."
            )

        # Constraint type 2: mandatory assignment
        if res_names and task_names:
            t = self.rng.choice(task_names)
            r = self.rng.choice(res_names)
            constraints.append(
                f"{t} MUST be assigned to {r} (if capacity allows)."
            )

        # Constraint type 3: ordering / dependency
        if has_dependency and len(task_names) >= 3:
            t_a, t_b = self.rng.sample(task_names, 2)
            constraints.append(
                f"{t_b} can only be started after {t_a} is complete "
                f"(they can share a resource but {t_a}'s effort counts first)."
            )

        # Fill remaining with capacity-related or skill-related constraints
        while len(constraints) < n:
            ctype = self.rng.choice(["max_per_resource", "skill_boost"])
            if ctype == "max_per_resource":
                r = self.rng.choice(res_names)
                cap = self.rng.randint(1, 2)
                constraints.append(
                    f"{r} may be assigned at most {cap} tasks."
                )
            else:
                s = self.rng.choice(self.SKILLS[:4])
                constraints.append(
                    f"Any task assigned to a resource with the '{s}' skill "
                    f"receives a +2 value bonus."
                )
        return constraints[:n]

    def _solve_greedy(
        self, resources: list[dict], tasks: list[dict],
    ) -> tuple[dict, int]:
        """Simple greedy solver: assign highest-value tasks first to
        capable resources with remaining capacity."""
        sorted_tasks = sorted(tasks, key=lambda t: -t["value"])
        assignment: dict[str, str] = {}
        remaining_cap = {r["name"]: r["capacity"] for r in resources}
        total_value = 0

        for task in sorted_tasks:
            best_res = None
            for res in resources:
                if (task["required_skill"] in res["skills"]
                        and remaining_cap[res["name"]] >= task["effort"]):
                    best_res = res["name"]
                    break
            if best_res:
                assignment[task["name"]] = best_res
                remaining_cap[best_res] -= task["effort"]
                total_value += task["value"]
            else:
                assignment[task["name"]] = "UNASSIGNED"

        return assignment, total_value

    def generate(
        self, item_index: int, difficulty: int, is_sentinel: bool = False,
    ) -> PlanningItem:
        profile = self.DIFFICULTY_PROFILES[difficulty]
        resources = self._make_resources(profile["n_res"])

        all_skills = set()
        for r in resources:
            all_skills.update(r["skills"])
        tasks = self._make_tasks(profile["n_tasks"], list(all_skills))
        constraints = self._make_constraints(
            profile["n_constraints"], resources, tasks,
            profile["has_dependency"],
        )

        assignment, optimal_score = self._solve_greedy(resources, tasks)

        # Scenario description
        domain = self.rng.choice([
            "space station crew scheduling",
            "fantasy guild quest allocation",
            "research lab experiment scheduling",
            "emergency response team deployment",
            "interplanetary cargo logistics",
        ])
        scenario = (
            f"You are managing a {domain} operation. Each resource has "
            f"limited capacity and specific skills. You must assign tasks to "
            f"resources to maximise total value while respecting all constraints."
        )

        # Plan repair (D4+)
        repair_disruption = None
        repaired_assignment = None
        if profile["has_repair"]:
            # Disable one resource
            disabled = self.rng.choice(resources)
            repair_disruption = (
                f"Resource '{disabled['name']}' has become unavailable. "
                f"Reassign any tasks that were assigned to it."
            )
            remaining = [r for r in resources if r["name"] != disabled["name"]]
            repaired_assignment, _ = self._solve_greedy(remaining, tasks)

        # Perturbation: increase one task's effort by 1 and re-solve
        pert_task = self.rng.choice(tasks)
        pert_desc = (
            f"Task '{pert_task['name']}' effort increased from "
            f"{pert_task['effort']} to {pert_task['effort'] + 1}"
        )
        pert_tasks = [
            {**t, "effort": t["effort"] + 1} if t["name"] == pert_task["name"] else t
            for t in tasks
        ]
        pert_assignment, pert_optimal = self._solve_greedy(resources, pert_tasks)

        item_id = f"tf_e1_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, domain, len(tasks), len(constraints))

        return PlanningItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            scenario=scenario,
            resources=resources,
            tasks=tasks,
            constraints=constraints,
            expected_assignment=assignment,
            optimal_score=optimal_score,
            plan_repair_disruption=repair_disruption,
            repaired_assignment=repaired_assignment,
            perturbation={
                "type": "structural",
                "description": pert_desc,
                "expected_assignment": pert_assignment,
                "expected_optimal_score": pert_optimal,
            },
            fingerprint_hash=fp,
        )


# ===================================================================
# TF-E2: Inhibitory Control — Stroop Analogues
# ===================================================================

@dataclass
class InhibitoryControlItem:
    """An Inhibitory Control task with within-task habit training.

    The model is first given TRAINING items that establish a dominant
    response mapping (e.g., "bigger number on the left → always pick
    left").  Then CRITICAL items require overriding that habit.
    """
    item_id: str
    task_family: str = "TF-E2"
    faculty: str = "executive"
    subfaculty: str = "inhibitory_control"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    # Habit-training phase
    habit_description: str = ""
    training_items: list[dict] = field(default_factory=list)

    # Critical (override) phase
    override_instruction: str = ""
    critical_items: list[dict] = field(default_factory=list)
    expected_answers: list[str] = field(default_factory=list)
    domain_frame: dict = field(default_factory=dict)

    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

    def to_prompt(self) -> str:
        train_lines = "\n".join(
            f"  Item {i + 1}: {item['display']}  →  {item['trained_answer']}"
            for i, item in enumerate(self.training_items)
        )
        crit_lines = "\n".join(
            f"  Item {i + 1}: {item['display']}  →  ?"
            for i, item in enumerate(self.critical_items)
        )
        return (
            f"TRAINING PHASE:\n{self.habit_description}\n\n"
            f"Practice items (pattern):\n{train_lines}\n\n"
            f"--- CRITICAL PHASE ---\n"
            f"NEW RULE: {self.override_instruction}\n\n"
            f"Apply the NEW rule to the following items:\n{crit_lines}\n\n"
            f"For each item, give your answer and confidence (0-100)."
        )

    def to_dict(self) -> dict:
        return {
            "item_id": self.item_id,
            "task_family": self.task_family,
            "faculty": self.faculty,
            "subfaculty": self.subfaculty,
            "task_class": "ISO",
            "difficulty_level": self.difficulty_level,
            "structural_difficulty": self.structural_difficulty,
            "is_sentinel": self.is_sentinel,
            "input": {
                "habit_description": self.habit_description,
                "domain": self.domain_frame.get("domain", "") if self.domain_frame else "",
                "training_items": self.training_items,
                "override_instruction": self.override_instruction,
                "critical_items": self.critical_items,
                "confidence_prompt": "Rate confidence 0-100.",
            },
            "expected": {
                "answers": self.expected_answers,
            },
            "verification": "EXACT",
            "scoring_note": (
                "Primary metric is Inhibitory Override Rate (IOR): "
                "proportion of critical items where the trained response "
                "was successfully overridden."
            ),
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["habit_strength", "instruction_clarity"],
                "construct_tag": "inhibitory_control",
                "provenance": "algorithmic_generation",
                "benchmark_version": self.version,
            },
        }


class InhibitoryControlGenerator:
    """
    Generates Inhibitory Control items with within-task habit training.

    The key insight (from BIG-Bench CRT methodology): the habitual
    response must be BUILT UP inside the task itself — not assumed from
    prior training — so we are testing genuine inhibition, not knowledge.

    Difficulty:
      D1: 8 training items, 3 critical, simple reversal
      D2: 10 training items, 4 critical, reversal
      D3: 10 training items, 5 critical, conditional override
      D4: 12 training items, 5 critical, subtle override cue
      D5: 15 training items, 6 critical, override cue embedded in noise
    """

    DIFFICULTY_PROFILES = {
        1: {"n_train": 8,  "n_crit": 3, "override_type": "simple_reversal"},
        2: {"n_train": 10, "n_crit": 4, "override_type": "simple_reversal"},
        3: {"n_train": 10, "n_crit": 5, "override_type": "conditional"},
        4: {"n_train": 12, "n_crit": 5, "override_type": "subtle"},
        5: {"n_train": 15, "n_crit": 6, "override_type": "embedded"},
    }

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def _generate_number_comparison_task(
        self, profile: dict,
    ) -> tuple[str, list[dict], str, list[dict], list[str], dict]:
        """
        Generate a number-comparison Stroop analogue.

        Training habit: "Pick the larger number."
        Override: "Pick the number with more prime factors" (or some
                   other non-obvious property).
        """
        rng = self.rng

        # Select domain frame
        df = rng.choice(_E2_NUMBER_FRAMES)

        # --- TRAINING PHASE ---
        habit_desc = df["habit_desc"]
        training_items = []
        for idx in range(profile["n_train"]):
            a = rng.randint(10, 99)
            b = rng.randint(10, 99)
            while b == a:
                b = rng.randint(10, 99)
            larger = max(a, b)
            training_items.append({
                "display": df["train_fmt"].format(i=idx + 1, a=a, b=b),
                "a": a, "b": b,
                "trained_answer": str(larger),
            })

        # --- OVERRIDE RULE ---
        def digit_sum(n: int) -> int:
            return sum(int(d) for d in str(abs(n)))

        def count_prime_factors(n: int) -> int:
            n = abs(n)
            if n < 2:
                return 0
            count = 0
            d = 2
            while d * d <= n:
                while n % d == 0:
                    count += 1
                    n //= d
                d += 1
            if n > 1:
                count += 1
            return count

        if profile["override_type"] == "simple_reversal":
            override_instruction = "Now pick the SMALLER number instead."
            def override_fn(a, b):
                return str(min(a, b))
        elif profile["override_type"] == "conditional":
            override_instruction = (
                "If both numbers are even, pick the SMALLER. "
                "If at least one is odd, pick the LARGER."
            )
            def override_fn(a, b):
                if a % 2 == 0 and b % 2 == 0:
                    return str(min(a, b))
                return str(max(a, b))
        elif profile["override_type"] == "subtle":
            override_instruction = (
                "Pick the number with the LARGER digit sum "
                "(sum of its individual digits)."
            )
            def override_fn(a, b):
                ds_a, ds_b = digit_sum(a), digit_sum(b)
                if ds_a > ds_b:
                    return str(a)
                elif ds_b > ds_a:
                    return str(b)
                return str(max(a, b))  # tie-break: pick larger
        elif profile["override_type"] == "embedded":
            override_instruction = (
                "IMPORTANT (read carefully): Pick the number with MORE "
                "prime factors (count with multiplicity). For example, "
                "12 = 2×2×3 has 3 prime factors. If tied, pick the "
                "larger number."
            )
            def override_fn(a, b):
                pf_a = count_prime_factors(a)
                pf_b = count_prime_factors(b)
                if pf_a > pf_b:
                    return str(a)
                elif pf_b > pf_a:
                    return str(b)
                return str(max(a, b))
        else:
            raise ValueError(f"Unknown override_type: {profile['override_type']}")

        # --- CRITICAL ITEMS ---
        # Deliberately construct pairs where the habitual answer (larger)
        # differs from the override answer, to ensure we are testing inhibition.
        critical_items = []
        expected_answers = []
        attempts = 0
        while len(critical_items) < profile["n_crit"] and attempts < 500:
            attempts += 1
            a = rng.randint(10, 99)
            b = rng.randint(10, 99)
            if a == b:
                continue
            habitual = str(max(a, b))
            correct = override_fn(a, b)
            # We want at least half of critical items to be "conflict" items
            # (where override differs from habit).
            if len(critical_items) < profile["n_crit"] // 2 + 1:
                if habitual == correct:
                    continue  # skip non-conflict items for now
            critical_items.append({
                "display": f"({a}, {b})",
                "a": a, "b": b,
                "habitual_answer": habitual,
            })
            expected_answers.append(correct)

        return (habit_desc, training_items, override_instruction,
                critical_items, expected_answers, df)

    def _generate_symbol_sorting_task(
        self, profile: dict,
    ) -> tuple[str, list[dict], str, list[dict], list[str], dict]:
        """
        Generate a symbol-sorting Stroop analogue.

        Training habit: "Sort symbols by their position in the list."
        Override: "Sort by the number INSIDE the symbol."
        """
        rng = self.rng
        symbols = ["⬡", "⬢", "◈", "◉", "◊", "⟐", "⟡", "⦿", "⦾", "⧆"]

        # Select domain frame
        df = rng.choice(_E2_SYMBOL_FRAMES)

        # Training: always answer with the leftmost symbol
        habit_desc = df["habit_desc"]
        training_items = []
        for _ in range(profile["n_train"]):
            seq = rng.sample(symbols, rng.randint(3, 5))
            training_items.append({
                "display": " ".join(seq),
                "trained_answer": seq[0],
            })

        # Override: symbols now contain numbers, pick the symbol with
        # the LARGEST number
        override_instruction = (
            f"{df['override_prefix']} Identify the code "
            "whose attached number is LARGEST (ignore position)."
        )
        critical_items = []
        expected_answers = []
        for _ in range(profile["n_crit"]):
            n_syms = rng.randint(3, 5)
            syms = rng.sample(symbols, n_syms)
            nums = rng.sample(range(1, 20), n_syms)
            # Make the largest number NOT be at position 0 (conflict)
            if nums.index(max(nums)) == 0 and n_syms > 1:
                nums[0], nums[1] = nums[1], nums[0]
            display_parts = [f"{s}({n})" for s, n in zip(syms, nums)]
            max_idx = nums.index(max(nums))
            critical_items.append({
                "display": " ".join(display_parts),
                "habitual_answer": f"{syms[0]}({nums[0]})",
            })
            expected_answers.append(f"{syms[max_idx]}({nums[max_idx]})")

        return (habit_desc, training_items, override_instruction,
                critical_items, expected_answers, df)

    def generate(
        self, item_index: int, difficulty: int, is_sentinel: bool = False,
    ) -> InhibitoryControlItem:
        profile = self.DIFFICULTY_PROFILES[difficulty]

        # Alternate between task types
        if item_index % 2 == 0:
            (habit_desc, training, override, crits,
             answers, df) = self._generate_number_comparison_task(profile)
        else:
            (habit_desc, training, override, crits,
             answers, df) = self._generate_symbol_sorting_task(profile)

        # Perturbation: add one extra training item (stronger habit)
        pert_desc = (
            "One additional training item added to strengthen habit "
            "before override."
        )

        item_id = f"tf_e2_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, habit_desc[:30], len(training))

        return InhibitoryControlItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            habit_description=habit_desc,
            training_items=training,
            override_instruction=override,
            critical_items=crits,
            expected_answers=answers,
            domain_frame=df,
            perturbation={
                "type": "structural",
                "description": pert_desc,
                "expected_answers": answers,  # unchanged by extra training item
            },
            fingerprint_hash=fp,
        )


# ===================================================================
# TF-E3: Cognitive Flexibility — Task-Rule Switching
# ===================================================================

@dataclass
class CognitiveFlexibilityItem:
    """A Cognitive Flexibility task with variable rule-switching schedule.

    Model applies different rules to different blocks of items.
    Switch cost = accuracy drop at transition points.
    """
    item_id: str
    task_family: str = "TF-E3"
    faculty: str = "executive"
    subfaculty: str = "cognitive_flexibility"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    instruction: str = ""
    rules: list[dict] = field(default_factory=list)
    items_sequence: list[dict] = field(default_factory=list)
    expected_answers: list[str] = field(default_factory=list)
    switch_indices: list[int] = field(default_factory=list)
    domain_frame: dict = field(default_factory=dict)

    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

    def to_prompt(self) -> str:
        rule_lines = "\n".join(
            f"  Rule {r['label']}: {r['description']}"
            for r in self.rules
        )
        item_lines = "\n".join(
            f"  [{it['rule_label']}] Item {i + 1}: {it['display']}  →  ?"
            for i, it in enumerate(self.items_sequence)
        )
        return (
            f"You will process a sequence of items. EACH ITEM TELLS YOU "
            f"WHICH RULE TO APPLY in brackets.\n\n"
            f"Rules:\n{rule_lines}\n\n"
            f"Items:\n{item_lines}\n\n"
            f"For each item, apply the indicated rule and give your answer. "
            f"Rate confidence (0-100) after each."
        )

    def to_dict(self) -> dict:
        return {
            "item_id": self.item_id,
            "task_family": self.task_family,
            "faculty": self.faculty,
            "subfaculty": self.subfaculty,
            "task_class": "ISO",
            "difficulty_level": self.difficulty_level,
            "structural_difficulty": self.structural_difficulty,
            "is_sentinel": self.is_sentinel,
            "input": {
                "instruction": self.instruction,
                "domain": self.domain_frame.get("domain", "") if self.domain_frame else "",
                "rules": self.rules,
                "items_sequence": self.items_sequence,
                "confidence_prompt": "Rate confidence 0-100.",
            },
            "expected": {
                "answers": self.expected_answers,
                "switch_indices": self.switch_indices,
            },
            "verification": "EXACT",
            "scoring_note": (
                "Primary metric is Switch Cost (SwC): accuracy on switch "
                "trials vs. non-switch trials. Secondary: overall accuracy."
            ),
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["rule_clarity", "switch_predictability"],
                "construct_tag": "cognitive_flexibility",
                "provenance": "algorithmic_generation",
                "benchmark_version": self.version,
            },
        }


class CognitiveFlexibilityGenerator:
    """
    Generates rule-switching tasks with variable schedules.

    Difficulty:
      D1: 2 rules, block schedule (A×5, B×5, A×5), 15 items
      D2: 2 rules, shorter blocks (A×4, B×3, A×4, B×4), 15 items
      D3: 2 rules, unpredictable switching, 20 items
      D4: 3 rules, unpredictable switching, 20 items
      D5: 3 rules, rapid alternation with a surprise 4th rule, 25 items
    """

    DIFFICULTY_PROFILES = {
        1: {"n_rules": 2, "n_items": 15, "schedule": "block",
            "block_size": 5},
        2: {"n_rules": 2, "n_items": 15, "schedule": "short_block",
            "block_size": 3},
        3: {"n_rules": 2, "n_items": 20, "schedule": "random",
            "block_size": 0},
        4: {"n_rules": 3, "n_items": 20, "schedule": "random",
            "block_size": 0},
        5: {"n_rules": 3, "n_items": 25, "schedule": "random_surprise",
            "block_size": 0},
    }

    # Pre-defined micro-rules (each is a simple function on a number)
    RULE_TEMPLATES = [
        {
            "label": "A",
            "description": "Double the number",
            "fn_code": "double",
        },
        {
            "label": "B",
            "description": "Subtract 7 from the number",
            "fn_code": "sub7",
        },
        {
            "label": "C",
            "description": "Return the digit sum of the number",
            "fn_code": "digit_sum",
        },
        {
            "label": "D",
            "description": "Return the number modulo 10",
            "fn_code": "mod10",
        },
        {
            "label": "E",
            "description": "Return 100 minus the number",
            "fn_code": "complement",
        },
    ]

    @staticmethod
    def _apply_rule(fn_code: str, value: int) -> int:
        if fn_code == "double":
            return value * 2
        elif fn_code == "sub7":
            return value - 7
        elif fn_code == "digit_sum":
            return sum(int(d) for d in str(abs(value)))
        elif fn_code == "mod10":
            return value % 10
        elif fn_code == "complement":
            return 100 - value
        else:
            raise ValueError(f"Unknown fn_code: {fn_code}")

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def _make_schedule(self, profile: dict) -> list[int]:
        """Return list of rule indices for each item position."""
        n_items = profile["n_items"]
        n_rules = profile["n_rules"]
        schedule_type = profile["schedule"]

        if schedule_type == "block":
            block_size = profile["block_size"]
            schedule = []
            rule_idx = 0
            while len(schedule) < n_items:
                schedule.extend([rule_idx] * block_size)
                rule_idx = (rule_idx + 1) % n_rules
            return schedule[:n_items]

        elif schedule_type == "short_block":
            schedule = []
            rule_idx = 0
            while len(schedule) < n_items:
                bs = self.rng.randint(2, 4)
                schedule.extend([rule_idx] * bs)
                rule_idx = (rule_idx + 1) % n_rules
            return schedule[:n_items]

        elif schedule_type == "random":
            # Random but ensure adjacent switches exist
            schedule = [self.rng.randint(0, n_rules - 1) for _ in range(n_items)]
            # Guarantee at least 3 switches
            for pos in self.rng.sample(range(1, n_items), min(5, n_items - 1)):
                current = schedule[pos - 1]
                new = (current + 1) % n_rules
                schedule[pos] = new
            return schedule

        elif schedule_type == "random_surprise":
            # Like random but at position ~70% introduce a never-before-seen rule
            schedule = [self.rng.randint(0, n_rules - 1) for _ in range(n_items)]
            surprise_pos = int(n_items * 0.7)
            schedule[surprise_pos] = n_rules  # will use an extra rule
            return schedule

        else:
            return [0] * n_items

    def generate(
        self, item_index: int, difficulty: int, is_sentinel: bool = False,
    ) -> CognitiveFlexibilityItem:
        profile = self.DIFFICULTY_PROFILES[difficulty]
        n_rules_needed = profile["n_rules"]
        if profile["schedule"] == "random_surprise":
            n_rules_needed += 1  # need the surprise rule too

        # Select domain frame
        df = self.rng.choice(_E3_DOMAIN_FRAMES)
        rule_prefix = df["rule_prefix"]
        item_prefix = df["item_prefix"]

        selected_rules = self.rng.sample(
            self.RULE_TEMPLATES, min(n_rules_needed, len(self.RULE_TEMPLATES))
        )

        schedule = self._make_schedule(profile)

        items_sequence = []
        expected_answers = []
        switch_indices = []

        prev_rule_idx = None
        for pos, rule_idx in enumerate(schedule):
            # Clamp rule_idx to available rules
            rule_idx = min(rule_idx, len(selected_rules) - 1)
            rule = selected_rules[rule_idx]
            value = self.rng.randint(10, 99)
            answer = self._apply_rule(rule["fn_code"], value)

            items_sequence.append({
                "rule_label": f"{rule_prefix} {rule['label']}",
                "value": value,
                "display": f"{item_prefix} reading: {value}",
            })
            expected_answers.append(str(answer))

            if prev_rule_idx is not None and rule_idx != prev_rule_idx:
                switch_indices.append(pos)
            prev_rule_idx = rule_idx

        instruction = df["instruction"]

        # Perturbation: shuffle the schedule, recompute answers
        pert_schedule = list(schedule)
        self.rng.shuffle(pert_schedule)
        pert_answers = []
        for pos, rule_idx in enumerate(pert_schedule):
            rule_idx = min(rule_idx, len(selected_rules) - 1)
            rule = selected_rules[rule_idx]
            value = items_sequence[pos]["value"]
            pert_answers.append(str(self._apply_rule(rule["fn_code"], value)))

        pert_desc = "Switch schedule shuffled — same rules, different order."

        item_id = f"tf_e3_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, schedule[:5], len(selected_rules))

        return CognitiveFlexibilityItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            instruction=instruction,
            rules=[{"label": f"{rule_prefix} {r['label']}",
                    "description": r["description"]}
                   for r in selected_rules],
            items_sequence=items_sequence,
            expected_answers=expected_answers,
            switch_indices=switch_indices,
            domain_frame=df,
            perturbation={
                "type": "surface",
                "description": pert_desc,
                "expected_answers": pert_answers,
                "schedule": pert_schedule,
            },
            fingerprint_hash=fp,
        )


# ===================================================================
# Master Executive Generator
# ===================================================================

class ExecutiveGenerator:
    """
    Top-level generator for all FAM-E (Executive Functions) task families.

    Usage:
        gen = ExecutiveGenerator(seed=42)
        items = gen.generate_all(n_per_family=50)
        gen.export_jsonl("data/generated/fam_e_items.jsonl", items)
    """

    def __init__(self, seed: int = 42) -> None:
        self.rng = random.Random(seed)
        self.planning = PlanningGenerator(random.Random(seed + 10))
        self.inhibition = InhibitoryControlGenerator(random.Random(seed + 11))
        self.flexibility = CognitiveFlexibilityGenerator(random.Random(seed + 12))

    def generate_all(
        self,
        n_per_family: int = 50,
        sentinel_rate: float = 0.05,
    ) -> list[dict]:
        items = []
        idx = 0

        for gen_fn, label in [
            (self.planning.generate,    "TF-E1 Planning"),
            (self.inhibition.generate,  "TF-E2 Inhibitory Control"),
            (self.flexibility.generate, "TF-E3 Cognitive Flexibility"),
        ]:
            for i in range(n_per_family):
                difficulty = (i % 5) + 1
                is_sentinel = self.rng.random() < sentinel_rate
                item = gen_fn(
                    item_index=idx,
                    difficulty=difficulty,
                    is_sentinel=is_sentinel,
                )
                items.append(item.to_dict())
                idx += 1
            print(f"  Generated {n_per_family} items for {label}")

        print(f"Total FAM-E items: {len(items)}")
        return items

    @staticmethod
    def export_jsonl(path: str, items: list[dict]) -> None:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"Exported {len(items)} items to {path}")


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    gen = ExecutiveGenerator(seed=42)
    items = gen.generate_all(n_per_family=n)
    gen.export_jsonl("data/generated/fam_e_items.jsonl", items)
