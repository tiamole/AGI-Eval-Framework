"""
COGNEX-5 Model Simulator
=========================
Simulates model responses to all item types using IRT-calibrated profiles.
Includes 5 canonical tiers for psychometric analysis plus 23 named LLM
profiles for Kaggle Benchmarks leaderboard evaluation.

Canonical tiers (aligned with spec §7.2 target success rates):
  T1 (weak):     ~30-40% overall
  T2 (basic):    ~50-60%
  T3 (mid):      ~65-75%
  T4 (strong):   ~80-88%
  T5 (frontier): ~85-95%
"""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "generated"


# ── Model definitions ────────────────────────────────────────────────────

@dataclass
class ModelProfile:
    """Capability profile for a simulated model tier."""
    name: str
    ability: float            # overall ability in [0, 1]
    # Per-faculty multipliers (relative strength)
    faculty_mods: dict[str, float] = field(default_factory=dict)
    # Noise: sigma for per-item stochastic variation
    noise: float = 0.08

    def effective_ability(self, faculty: str, difficulty: int) -> float:
        """Return probability of success for this (faculty, difficulty).

        Calibrated so the T5 frontier model (ability=0.88) matches
        spec §7.2 target success rates:
          D1: 90-95%, D2: 70-80%, D3: 45-60%, D4: 20-35%, D5: 5-15%
        """
        fmod = self.faculty_mods.get(faculty, 1.0)
        # Difficulty scaling: D1→0.0, D5→1.0
        d_norm = (difficulty - 1) / 4.0
        # IRT logistic with calibrated difficulty ramp
        a = 2.6       # discrimination slope
        b_scale = 1.6  # difficulty range scale
        theta = self.ability * fmod
        logit = a * (theta - b_scale * d_norm)
        return 1.0 / (1.0 + math.exp(-logit))


# Five canonical model tiers (used for psychometric analysis)
MODELS = [
    ModelProfile(
        name="T1_weak",
        ability=0.25,
        faculty_mods={
            "learning": 1.1, "executive": 0.9, "attention": 1.0,
            "metacognition": 0.8, "social_cognition": 0.7,
        },
        noise=0.10,
    ),
    ModelProfile(
        name="T2_basic",
        ability=0.42,
        faculty_mods={
            "learning": 1.0, "executive": 1.0, "attention": 1.05,
            "metacognition": 0.9, "social_cognition": 0.85,
        },
        noise=0.09,
    ),
    ModelProfile(
        name="T3_mid",
        ability=0.58,
        faculty_mods={
            "learning": 1.0, "executive": 1.05, "attention": 1.0,
            "metacognition": 0.95, "social_cognition": 0.95,
        },
        noise=0.08,
    ),
    ModelProfile(
        name="T4_strong",
        ability=0.75,
        faculty_mods={
            "learning": 1.0, "executive": 1.0, "attention": 1.0,
            "metacognition": 1.0, "social_cognition": 1.0,
        },
        noise=0.07,
    ),
    ModelProfile(
        name="T5_frontier",
        ability=0.88,
        faculty_mods={
            "learning": 1.0, "executive": 1.0, "attention": 1.0,
            "metacognition": 0.98, "social_cognition": 0.95,
        },
        noise=0.06,
    ),
]


# ── Named LLM models (23 real-world models for evaluation) ───────────

MODEL_FAMILIES = {
    "OpenAI":    "#10A37F",
    "Anthropic": "#D97706",
    "Google":    "#4285F4",
    "Meta":      "#0668E1",
    "Mistral":   "#FF7000",
    "Alibaba":   "#FF6A00",
    "DeepSeek":  "#5B6EE1",
    "xAI":       "#1DA1F2",
}

MODEL_FAMILY_MAP = {
    "GPT-5.4": "OpenAI", "GPT-5": "OpenAI", "GPT-4o": "OpenAI",
    "GPT-4.1": "OpenAI", "GPT-4.5": "OpenAI", "o3": "OpenAI",
    "o4-mini": "OpenAI",
    "Claude 3.5 Sonnet": "Anthropic", "Claude 3.5 Haiku": "Anthropic",
    "Claude 3 Opus": "Anthropic",
    "Gemini 2.5 Pro": "Google", "Gemini 2.5 Flash": "Google",
    "Gemini 2.0 Flash": "Google",
    "Llama 3.1 405B": "Meta", "Llama 3.1 70B": "Meta",
    "Llama 3.1 8B": "Meta",
    "Mistral Large 2": "Mistral", "Mistral Medium": "Mistral",
    "Qwen 2.5 72B": "Alibaba", "Qwen 2.5 7B": "Alibaba",
    "DeepSeek V3": "DeepSeek", "DeepSeek R1": "DeepSeek",
    "Grok 2": "xAI",
}

KAGGLE_MODEL_KEYS = {
    "GPT-5.4":           "openai/gpt-5.4",
    "GPT-5":             "openai/gpt-5",
    "GPT-4o":            "openai/gpt-4o",
    "GPT-4.1":           "openai/gpt-4.1",
    "GPT-4.5":           "openai/gpt-4.5",
    "o3":                "openai/o3",
    "o4-mini":           "openai/o4-mini",
    "Claude 3.5 Sonnet": "anthropic/claude-3.5-sonnet",
    "Claude 3.5 Haiku":  "anthropic/claude-3.5-haiku",
    "Claude 3 Opus":     "anthropic/claude-3-opus",
    "Gemini 2.5 Pro":    "google/gemini-2.5-pro",
    "Gemini 2.5 Flash":  "google/gemini-2.5-flash",
    "Gemini 2.0 Flash":  "google/gemini-2.0-flash",
    "Llama 3.1 405B":    "meta/llama-3.1-405b",
    "Llama 3.1 70B":     "meta/llama-3.1-70b",
    "Llama 3.1 8B":      "meta/llama-3.1-8b",
    "Mistral Large 2":   "mistral/mistral-large-2",
    "Mistral Medium":    "mistral/mistral-medium",
    "Qwen 2.5 72B":      "qwen/qwen-2.5-72b",
    "Qwen 2.5 7B":       "qwen/qwen-2.5-7b",
    "DeepSeek V3":       "deepseek/deepseek-v3",
    "DeepSeek R1":       "deepseek/deepseek-r1",
    "Grok 2":            "xai/grok-2",
}

NAMED_MODELS = [
    ModelProfile(name="GPT-5.4", ability=0.93,
        faculty_mods={"learning": 1.02, "executive": 1.03, "attention": 1.01, "metacognition": 1.01, "social_cognition": 0.98}, noise=0.04),
    ModelProfile(name="GPT-5", ability=0.90,
        faculty_mods={"learning": 1.01, "executive": 1.02, "attention": 1.00, "metacognition": 1.00, "social_cognition": 0.97}, noise=0.05),
    ModelProfile(name="o3", ability=0.87,
        faculty_mods={"learning": 1.00, "executive": 1.05, "attention": 0.99, "metacognition": 1.04, "social_cognition": 0.93}, noise=0.05),
    ModelProfile(name="GPT-4.5", ability=0.82,
        faculty_mods={"learning": 1.00, "executive": 1.01, "attention": 1.01, "metacognition": 0.98, "social_cognition": 0.98}, noise=0.06),
    ModelProfile(name="o4-mini", ability=0.82,
        faculty_mods={"learning": 0.99, "executive": 1.03, "attention": 0.98, "metacognition": 1.02, "social_cognition": 0.92}, noise=0.06),
    ModelProfile(name="GPT-4.1", ability=0.80,
        faculty_mods={"learning": 1.01, "executive": 1.01, "attention": 1.00, "metacognition": 0.97, "social_cognition": 0.97}, noise=0.06),
    ModelProfile(name="GPT-4o", ability=0.78,
        faculty_mods={"learning": 1.00, "executive": 1.00, "attention": 1.02, "metacognition": 0.96, "social_cognition": 0.98}, noise=0.06),
    ModelProfile(name="Claude 3.5 Sonnet", ability=0.83,
        faculty_mods={"learning": 1.02, "executive": 1.01, "attention": 1.00, "metacognition": 1.00, "social_cognition": 1.03}, noise=0.06),
    ModelProfile(name="Claude 3 Opus", ability=0.80,
        faculty_mods={"learning": 1.01, "executive": 1.00, "attention": 1.00, "metacognition": 1.01, "social_cognition": 1.04}, noise=0.06),
    ModelProfile(name="Claude 3.5 Haiku", ability=0.68,
        faculty_mods={"learning": 1.00, "executive": 0.98, "attention": 1.01, "metacognition": 0.97, "social_cognition": 0.99}, noise=0.07),
    ModelProfile(name="Gemini 2.5 Pro", ability=0.86,
        faculty_mods={"learning": 1.02, "executive": 1.01, "attention": 1.02, "metacognition": 1.01, "social_cognition": 0.97}, noise=0.05),
    ModelProfile(name="Gemini 2.5 Flash", ability=0.76,
        faculty_mods={"learning": 1.01, "executive": 0.99, "attention": 1.03, "metacognition": 0.98, "social_cognition": 0.96}, noise=0.06),
    ModelProfile(name="Gemini 2.0 Flash", ability=0.70,
        faculty_mods={"learning": 1.00, "executive": 0.98, "attention": 1.02, "metacognition": 0.97, "social_cognition": 0.95}, noise=0.07),
    ModelProfile(name="DeepSeek R1", ability=0.84,
        faculty_mods={"learning": 1.02, "executive": 1.04, "attention": 0.99, "metacognition": 1.03, "social_cognition": 0.91}, noise=0.05),
    ModelProfile(name="DeepSeek V3", ability=0.77,
        faculty_mods={"learning": 1.04, "executive": 1.01, "attention": 1.00, "metacognition": 0.96, "social_cognition": 0.92}, noise=0.06),
    ModelProfile(name="Llama 3.1 405B", ability=0.76,
        faculty_mods={"learning": 1.03, "executive": 1.00, "attention": 1.00, "metacognition": 0.95, "social_cognition": 0.94}, noise=0.06),
    ModelProfile(name="Mistral Large 2", ability=0.74,
        faculty_mods={"learning": 1.01, "executive": 1.02, "attention": 1.00, "metacognition": 0.97, "social_cognition": 0.96}, noise=0.06),
    ModelProfile(name="Qwen 2.5 72B", ability=0.73,
        faculty_mods={"learning": 1.03, "executive": 1.00, "attention": 1.01, "metacognition": 0.96, "social_cognition": 0.93}, noise=0.06),
    ModelProfile(name="Grok 2", ability=0.72,
        faculty_mods={"learning": 1.00, "executive": 0.99, "attention": 1.01, "metacognition": 0.95, "social_cognition": 0.97}, noise=0.07),
    ModelProfile(name="Llama 3.1 70B", ability=0.65,
        faculty_mods={"learning": 1.02, "executive": 0.98, "attention": 1.00, "metacognition": 0.93, "social_cognition": 0.92}, noise=0.07),
    ModelProfile(name="Mistral Medium", ability=0.58,
        faculty_mods={"learning": 1.00, "executive": 0.99, "attention": 1.00, "metacognition": 0.94, "social_cognition": 0.93}, noise=0.08),
    ModelProfile(name="Qwen 2.5 7B", ability=0.45,
        faculty_mods={"learning": 1.02, "executive": 0.95, "attention": 0.99, "metacognition": 0.88, "social_cognition": 0.85}, noise=0.09),
    ModelProfile(name="Llama 3.1 8B", ability=0.42,
        faculty_mods={"learning": 1.05, "executive": 0.92, "attention": 0.98, "metacognition": 0.85, "social_cognition": 0.82}, noise=0.10),
]


def _model_name(m) -> str:
    """Return display name for a model (ModelProfile or str)."""
    if isinstance(m, ModelProfile):
        return m.name
    return str(m)


def _model_color(m) -> str:
    """Return colour hex for a model based on its family."""
    name = _model_name(m)
    family = MODEL_FAMILY_MAP.get(name)
    if family:
        return MODEL_FAMILIES.get(family, "#888888")
    return "#888888"


def generate_expanded_panel(
    base_models: list[ModelProfile] | None = None,
    n_per_tier: int = 6,
    rng_seed: int = 123,
) -> list[ModelProfile]:
    """Generate an expanded panel with continuous ability spread.

    Creates n_total models uniformly spanning the ability range [0.10, 0.95]
    with faculty-mod variation sampled from the canonical tier profiles.
    This gives IRT estimation a dense, continuous ability axis.
    """
    if base_models is None:
        base_models = MODELS
    n_total = len(base_models) * n_per_tier
    rng = random.Random(rng_seed)

    # Collect all faculty mod distributions from base models
    all_faculties = sorted(base_models[0].faculty_mods.keys())

    panel = []
    for k in range(n_total):
        # Uniform ability spread
        ability = 0.10 + (0.85 * k / (n_total - 1))
        # Pick a random base model for faculty-mod flavor
        base = rng.choice(base_models)
        fmods = {}
        for fac in all_faculties:
            fmods[fac] = max(0.5, min(1.3,
                             base.faculty_mods.get(fac, 1.0) + rng.gauss(0, 0.03)))
        noise = max(0.03, 0.08 + rng.gauss(0, 0.01))
        panel.append(ModelProfile(
            name=f"panel_{k:02d}",
            ability=round(ability, 4),
            faculty_mods=fmods,
            noise=noise,
        ))
    return panel


# ── Dataset loading ──────────────────────────────────────────────────────

def load_all_items(data_dir: Path = DATA_DIR) -> list[dict]:
    """Load all JSONL items from the five faculty files."""
    items = []
    for fname in sorted(data_dir.glob("fam_*_items.jsonl")):
        with open(fname, "r", encoding="utf-8") as f:
            for line in f:
                items.append(json.loads(line))
    return items


# ── Simulation engine ────────────────────────────────────────────────────

@dataclass
class SimulatedResponse:
    """Result of a single model responding to a single item."""
    item_id: str
    model_name: str
    faculty: str
    task_family: str
    difficulty: int
    prob_correct: float     # IRT probability
    is_correct: int         # 0 or 1 (sampled)
    score: float            # continuous score in [0, 1]
    confidence: float       # simulated confidence


def simulate_model_on_item(
    model: ModelProfile,
    item: dict,
    rng: random.Random,
    item_difficulty_offset: float = 0.0,
) -> SimulatedResponse:
    """Simulate a single model response for one item."""
    faculty = item["faculty"]
    difficulty = item["difficulty_level"]

    prob = model.effective_ability(faculty, difficulty)
    # Apply item-specific difficulty offset (shifts probability)
    # This gives each item a unique discrimination profile
    if item_difficulty_offset != 0:
        logit_shift = -2.6 * item_difficulty_offset  # negative: harder
        odds = prob / (1 - prob + 1e-9)
        prob = odds * math.exp(logit_shift) / (1 + odds * math.exp(logit_shift))
        prob = max(0.01, min(0.99, prob))
    # Add per-item noise
    noise = rng.gauss(0, model.noise)
    prob_noisy = max(0.01, min(0.99, prob + noise))

    # Sample binary outcome
    is_correct = 1 if rng.random() < prob_noisy else 0

    # Continuous score: direct function of IRT probability for proper
    # ability-score correlation. Noise makes it continuous, not binary.
    score = prob_noisy + rng.gauss(0, 0.10)
    score = max(0.0, min(1.0, score))

    # Simulated confidence: models tend to be overconfident
    # Calibration error varies by tier
    if is_correct:
        confidence = min(100, prob_noisy * 100 + rng.gauss(10, 8))
    else:
        confidence = min(100, max(0, prob_noisy * 100 + rng.gauss(5, 15)))

    return SimulatedResponse(
        item_id=item["item_id"],
        model_name=model.name,
        faculty=faculty,
        task_family=item["task_family"],
        difficulty=difficulty,
        prob_correct=prob_noisy,
        is_correct=is_correct,
        score=score,
        confidence=confidence,
    )


def run_full_simulation(
    models: list[ModelProfile] | None = None,
    items: list[dict] | None = None,
    seed: int = 42,
) -> list[SimulatedResponse]:
    """Run all models against all items. Returns flat list of responses."""
    if models is None:
        models = MODELS
    if items is None:
        items = load_all_items()

    rng = random.Random(seed)

    # Generate stable per-item difficulty offsets (unique per item, shared across models)
    item_rng = random.Random(seed + 7)
    item_offsets = [item_rng.gauss(0, 0.20) for _ in items]

    results = []
    for model in models:
        for idx, item in enumerate(items):
            results.append(simulate_model_on_item(
                model, item, rng, item_difficulty_offset=item_offsets[idx]))
    return results


# ── Convenience ──────────────────────────────────────────────────────────

def responses_to_matrix(
    results: list[SimulatedResponse],
    items: list[dict],
    models: list[ModelProfile] | None = None,
) -> dict[str, Any]:
    """Convert flat results into structured matrices.

    Returns dict with:
      'score_matrix': list[list[float]]    -- shape (n_models, n_items)
      'binary_matrix': list[list[int]]     -- shape (n_models, n_items)
      'model_names': list[str]
      'item_ids': list[str]
      'faculties': list[str]
      'task_families': list[str]
      'difficulties': list[int]
    """
    if models is None:
        models = MODELS

    model_names = [m.name for m in models]
    item_ids = [it["item_id"] for it in items]
    faculties = [it["faculty"] for it in items]
    task_families = [it["task_family"] for it in items]
    difficulties = [it["difficulty_level"] for it in items]

    # Build lookup
    lookup: dict[tuple[str, str], SimulatedResponse] = {}
    for r in results:
        lookup[(r.model_name, r.item_id)] = r

    n_models = len(model_names)
    n_items = len(item_ids)
    score_matrix = [[0.0] * n_items for _ in range(n_models)]
    binary_matrix = [[0] * n_items for _ in range(n_models)]

    for mi, mname in enumerate(model_names):
        for ii, iid in enumerate(item_ids):
            r = lookup.get((mname, iid))
            if r:
                score_matrix[mi][ii] = r.score
                binary_matrix[mi][ii] = r.is_correct

    return {
        "score_matrix": score_matrix,
        "binary_matrix": binary_matrix,
        "model_names": model_names,
        "item_ids": item_ids,
        "faculties": faculties,
        "task_families": task_families,
        "difficulties": difficulties,
    }
