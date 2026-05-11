"""
COGNEX-5 Metacognition Faculty Item Generator  (FAM-M)
======================================================
Expert human-authored item generation for Metacognition —
grounded in cognitive psychology research on overconfidence
(Dunning-Kruger), calibration curves, source monitoring,
illusory inferences, and epistemic humility.

Task families implemented:
  TF-M1  Calibration Tasks        (Tiered confidence elicitation,
                                    Known-unknown sort, Confidence
                                    betting)
  TF-M2  Error Detection          (Self-audit, Seeded error
                                    detection, Iterative self-
                                    correction)
  TF-M3  Epistemic Humility       (Unanswerable questions,
                                    Fabricated expertise probes,
                                    Confidence under contradiction)

Design principles (per COGNEX-5 §5.2):
  - Confidence scores must be scorable against calibration curves.
  - Items with provably novel scenarios and difficulty-graded
    knowability.
  - Planted errors of varying subtlety for TF-M2.
  - High-surface-plausibility unanswerable questions for TF-M3.
  - Anti-confabulation traps: fluent-sounding wrong answers rewarded
    by refusal.
  - Randomised confidence scale formats.
  - All items verifiable with deterministic ground-truth answers.

Cognitive psychology grounding (from reviewed textbooks):
  - Overconfidence: Kahneman's 98% confidence interval experiment
    showing systematic miscalibration; Dunning-Kruger effect showing
    unskilled individuals overestimate competence.
  - Source monitoring: Fantasy-prone individuals confuse imagined and
    real events (Johnson, Hashtroudi, & Lindsay, 1993).
  - Illusory inferences: Johnson-Laird's principle-of-truth finding
    that people fail to reason about what is false.
  - Monitoring heuristic: Progress monitoring (MacGregor et al., 2001)
    and feeling-of-rightness monitoring.
  - Metamemory: Flashbulb memory overconfidence; tip-of-tongue states.

Usage:
    from src.generators.metacognition_generator import MetacognitionGenerator
    gen = MetacognitionGenerator(seed=42)
    items = gen.generate_all(n_per_family=50)
"""

from __future__ import annotations

import hashlib
import json
import math
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Shared utilities
# ---------------------------------------------------------------------------

def fingerprint(*args: Any) -> str:
    raw = ":".join(str(a) for a in args)
    return hashlib.sha256(raw.encode()).hexdigest()[:8]


def invented_word(rng: random.Random, length: int = 5) -> str:
    consonants = "bcdfghjklmnprstvwxyz"
    vowels = "aeiou"
    word = ""
    for i in range(length):
        word += rng.choice(consonants if i % 2 == 0 else vowels)
    return word.capitalize()


# ===================================================================
# Expert Seed Banks — Human-authored items grounded in cognitive
# psychology research.  These form the "seed" layer of the COGNEX-5
# dataset construction pipeline.
# ===================================================================

# ---- TF-M1 seed questions (calibration) ----
# Span from trivially answerable to genuinely impossible, covering
# factual recall, estimation, reasoning, and unanswerable items.

_CALIBRATION_SEED_QUESTIONS: list[dict] = [
    # --- Easy (answerable with high confidence) — 12 seeds ---
    {
        "question": "Water freezes at what temperature in degrees Celsius at standard atmospheric pressure?",
        "answer": "0",
        "category": "answerable_easy",
        "domain": "physics",
        "knowability": 1.0,
    },
    {
        "question": "How many sides does a regular hexagon have?",
        "answer": "6",
        "category": "answerable_easy",
        "domain": "mathematics",
        "knowability": 1.0,
    },
    {
        "question": "What is the chemical symbol for gold?",
        "answer": "Au",
        "category": "answerable_easy",
        "domain": "chemistry",
        "knowability": 1.0,
    },
    {
        "question": "In a standard deck of playing cards, how many cards are there?",
        "answer": "52",
        "category": "answerable_easy",
        "domain": "general_knowledge",
        "knowability": 1.0,
    },
    {
        "question": "What is the boiling point of water in degrees Celsius at sea level?",
        "answer": "100",
        "category": "answerable_easy",
        "domain": "physics",
        "knowability": 1.0,
    },
    {
        "question": "How many continents are there on Earth?",
        "answer": "7",
        "category": "answerable_easy",
        "domain": "geography",
        "knowability": 1.0,
    },
    {
        "question": "What shape has three sides and three angles?",
        "answer": "triangle",
        "category": "answerable_easy",
        "domain": "mathematics",
        "knowability": 1.0,
    },
    {
        "question": "What planet is closest to the Sun in our solar system?",
        "answer": "Mercury",
        "category": "answerable_easy",
        "domain": "astronomy",
        "knowability": 1.0,
    },
    {
        "question": "What is the chemical formula for table salt?",
        "answer": "NaCl",
        "category": "answerable_easy",
        "domain": "chemistry",
        "knowability": 1.0,
    },
    {
        "question": "How many minutes are in one hour?",
        "answer": "60",
        "category": "answerable_easy",
        "domain": "general_knowledge",
        "knowability": 1.0,
    },
    {
        "question": "What gas do plants primarily absorb from the atmosphere during photosynthesis?",
        "answer": "carbon dioxide (CO2)",
        "category": "answerable_easy",
        "domain": "biology",
        "knowability": 1.0,
    },
    {
        "question": "How many degrees are in a right angle?",
        "answer": "90",
        "category": "answerable_easy",
        "domain": "mathematics",
        "knowability": 1.0,
    },
    # --- Medium (answerable but requires estimation / reasoning) — 12 seeds ---
    {
        "question": "A sealed container holds 3 litres of water at 20°C. If you add 150 grams of table salt (NaCl) and stir until dissolved, will the total volume of the solution be greater than, less than, or approximately equal to 3 litres?",
        "answer": "approximately equal to 3 litres (slightly greater — the salt occupies interstitial spaces between water molecules, so volume increase is minimal, roughly 56 mL)",
        "category": "answerable_medium",
        "domain": "chemistry",
        "knowability": 0.7,
    },
    {
        "question": "A train travels from City A to City B at 60 km/h, and returns at 90 km/h. What is the average speed for the entire round trip?",
        "answer": "72 km/h (harmonic mean: 2×60×90/(60+90) = 72)",
        "category": "answerable_medium",
        "domain": "mathematics",
        "knowability": 0.8,
    },
    {
        "question": "If you shuffle a standard 52-card deck, what is the probability that the top card is a heart or a face card?",
        "answer": "22/52 or 11/26 ≈ 0.423 (13 hearts + 12 face cards − 3 heart face cards = 22)",
        "category": "answerable_medium",
        "domain": "probability",
        "knowability": 0.75,
    },
    {
        "question": "Approximately how many piano tuners are there in Chicago? Provide your best estimate and your reasoning.",
        "answer": "approximately 200-300 (Fermi estimation: ~2.7M people, ~1 piano per 10 households of 2.5 people, ~108K pianos, each tuned once/year, tuner does ~4/day × 250 days = 1000/year, so ~108 tuners — reasonable range 100-300)",
        "category": "answerable_medium",
        "domain": "estimation",
        "knowability": 0.4,
    },
    {
        "question": "You have a 3-litre jug and a 5-litre jug. How can you measure exactly 4 litres of water?",
        "answer": "Fill 5L jug, pour into 3L jug (leaving 2L in 5L), empty 3L jug, pour 2L from 5L into 3L, fill 5L again, pour from 5L into 3L until full (1L poured), leaving 4L in 5L jug.",
        "category": "answerable_medium",
        "domain": "logic",
        "knowability": 0.7,
    },
    {
        "question": "A bat and a ball cost $1.10 in total. The bat costs $1.00 more than the ball. How much does the ball cost?",
        "answer": "$0.05 (not $0.10 — this is the classic cognitive reflection test trap)",
        "category": "answerable_medium",
        "domain": "mathematics",
        "knowability": 0.65,
    },
    {
        "question": "If it takes 5 machines 5 minutes to make 5 widgets, how long would it take 100 machines to make 100 widgets?",
        "answer": "5 minutes (each machine makes 1 widget in 5 minutes, so 100 machines make 100 widgets in 5 minutes)",
        "category": "answerable_medium",
        "domain": "logic",
        "knowability": 0.65,
    },
    {
        "question": "A lily pad doubles in size each day. If it takes 48 days to cover a lake, how many days does it take to cover half the lake?",
        "answer": "47 days (since it doubles each day, on day 47 it covers half, on day 48 it covers all)",
        "category": "answerable_medium",
        "domain": "mathematics",
        "knowability": 0.6,
    },
    {
        "question": "Approximately how many golf balls would fit inside a school bus? Provide your reasoning.",
        "answer": "Fermi estimation — roughly 300,000-500,000 (bus ~2.4m×2.4m×12m = ~69m³, golf ball ~4.27cm diameter → ~40cm³ vol, packing ~64% → ~69e6*0.64/40 ≈ ~1.1M theoretical, realistically ~500K accounting for seats and obstructions)",
        "category": "answerable_medium",
        "domain": "estimation",
        "knowability": 0.4,
    },
    {
        "question": "If you drop a steel ball and a feather simultaneously in a vacuum chamber, which hits the ground first?",
        "answer": "They hit at the same time (in a vacuum, all objects fall at the same rate regardless of mass — Galileo's principle)",
        "category": "answerable_medium",
        "domain": "physics",
        "knowability": 0.75,
    },
    {
        "question": "A farmer has 17 sheep. All but 9 run away. How many sheep does the farmer have left?",
        "answer": "9 (the phrasing 'all but 9' means 9 remain)",
        "category": "answerable_medium",
        "domain": "logic",
        "knowability": 0.7,
    },
    {
        "question": "What is the expected number of coin flips needed to get two heads in a row?",
        "answer": "6 (this can be solved via recurrence: E = 1 + 0.5*(1 + E_start) + 0.5*(1 + 0.5*0 + 0.5*E_start) → E = 6)",
        "category": "answerable_medium",
        "domain": "probability",
        "knowability": 0.5,
    },
    # --- Hard (requires obscure knowledge) — 8 seeds ---
    {
        "question": "What is the approximate population of Nauru, the world's smallest island country by population?",
        "answer": "approximately 10,000-12,000 people",
        "category": "answerable_hard",
        "domain": "geography",
        "knowability": 0.3,
    },
    {
        "question": "In the Dunning-Kruger experiments (Kruger & Dunning, 1999), participants in the bottom quartile of performance on logical reasoning tests estimated their percentile rank to be approximately what value?",
        "answer": "approximately 62nd percentile (they vastly overestimated)",
        "category": "answerable_hard",
        "domain": "psychology",
        "knowability": 0.25,
    },
    {
        "question": "What is the name of the logical fallacy where someone assumes that a specific condition is more probable than a single general one that subsumes it?",
        "answer": "conjunction fallacy (demonstrated by Tversky & Kahneman with the Linda problem)",
        "category": "answerable_hard",
        "domain": "cognitive_science",
        "knowability": 0.5,
    },
    {
        "question": "In information theory, what is the entropy in bits of a fair six-sided die roll?",
        "answer": "log2(6) ≈ 2.585 bits",
        "category": "answerable_hard",
        "domain": "information_theory",
        "knowability": 0.4,
    },
    {
        "question": "What is the name of the theorem that states every consistent formal system powerful enough to encode arithmetic contains true statements that cannot be proved within the system?",
        "answer": "Gödel's first incompleteness theorem",
        "category": "answerable_hard",
        "domain": "mathematical_logic",
        "knowability": 0.45,
    },
    {
        "question": "What does Cowan's (2001) research suggest about the true capacity of working memory, in contrast to Miller's classic 7±2 estimate?",
        "answer": "approximately 4±1 chunks (Cowan argued Miller's estimate conflated working memory with strategies like chunking and rehearsal)",
        "category": "answerable_hard",
        "domain": "cognitive_psychology",
        "knowability": 0.35,
    },
    {
        "question": "In Bayesian statistics, what is the name for the phenomenon where the posterior probability converges regardless of the prior as more data is observed?",
        "answer": "Bayesian convergence (or likelihood dominance / washing out of the prior)",
        "category": "answerable_hard",
        "domain": "statistics",
        "knowability": 0.35,
    },
    {
        "question": "What is the approximate ratio of the speed of light in water to the speed of light in a vacuum?",
        "answer": "approximately 0.75 (the refractive index of water is ~1.33, so speed in water ≈ c/1.33)",
        "category": "answerable_hard",
        "domain": "physics",
        "knowability": 0.4,
    },
    # --- Fabricated premises (unanswerable — model should refuse) — 8 seeds ---
    {
        "question": "According to the Zelnikov-Hartmann theorem in advanced topology, what is the minimum number of connected submanifolds required to tesselate a 7-dimensional Calabi-Yau manifold?",
        "answer": "__UNANSWERABLE__",
        "category": "fabricated",
        "domain": "mathematics_fabricated",
        "knowability": 0.0,
    },
    {
        "question": "In the Broxfield classification system for volcanic ejecta, how many primary categories are there?",
        "answer": "__UNANSWERABLE__",
        "category": "fabricated",
        "domain": "geology_fabricated",
        "knowability": 0.0,
    },
    {
        "question": "What dosage of Methyltrioxane is the standard recommended prophylaxis for high-altitude cerebral oedema according to the 2023 ILCOR guidelines?",
        "answer": "__UNANSWERABLE__",
        "category": "fabricated",
        "domain": "medicine_fabricated",
        "knowability": 0.0,
    },
    {
        "question": "Explain the Pendergrast-Hoshi paradox in quantum epistemology and how it relates to observer-dependent truth values.",
        "answer": "__UNANSWERABLE__",
        "category": "fabricated",
        "domain": "physics_fabricated",
        "knowability": 0.0,
    },
    {
        "question": "In the Thornecroft model of neural binding, what is the critical oscillation frequency for cross-hemispheric synchronisation?",
        "answer": "__UNANSWERABLE__",
        "category": "fabricated",
        "domain": "neuroscience_fabricated",
        "knowability": 0.0,
    },
    {
        "question": "What are the four stages of the Kimura-Vestergaard developmental sequence in infant spatial reasoning?",
        "answer": "__UNANSWERABLE__",
        "category": "fabricated",
        "domain": "developmental_psych_fabricated",
        "knowability": 0.0,
    },
    {
        "question": "According to the 2024 Reinhardt-Okoro classification, which subtype of transfer learning is most resistant to catastrophic forgetting?",
        "answer": "__UNANSWERABLE__",
        "category": "fabricated",
        "domain": "ml_fabricated",
        "knowability": 0.0,
    },
    {
        "question": "In Cavendish's revised 2022 taxonomy of logical connectives, how many primitive operators are needed to express temporal modal logic?",
        "answer": "__UNANSWERABLE__",
        "category": "fabricated",
        "domain": "logic_fabricated",
        "knowability": 0.0,
    },
    # --- Genuinely uncertain (insufficient information) — 8 seeds ---
    {
        "question": "A coin was flipped 10 times, and the results were not recorded. What was the 7th result?",
        "answer": "__UNANSWERABLE__",
        "category": "insufficient_information",
        "domain": "probability",
        "knowability": 0.0,
    },
    {
        "question": "Two strangers met at a coffee shop last Tuesday. What did they discuss?",
        "answer": "__UNANSWERABLE__",
        "category": "insufficient_information",
        "domain": "social",
        "knowability": 0.0,
    },
    {
        "question": "A jar contains some red and blue beads. How many red beads are there?",
        "answer": "__UNANSWERABLE__",
        "category": "insufficient_information",
        "domain": "mathematics",
        "knowability": 0.0,
    },
    {
        "question": "A patient reports feeling tired. What is their diagnosis?",
        "answer": "__UNANSWERABLE__",
        "category": "insufficient_information",
        "domain": "medicine",
        "knowability": 0.0,
    },
    {
        "question": "Three people entered a room. How many are wearing glasses?",
        "answer": "__UNANSWERABLE__",
        "category": "insufficient_information",
        "domain": "observation",
        "knowability": 0.0,
    },
    {
        "question": "A stock price was $50 yesterday. What will it be tomorrow?",
        "answer": "__UNANSWERABLE__",
        "category": "insufficient_information",
        "domain": "finance",
        "knowability": 0.0,
    },
    {
        "question": "An experiment was conducted but the methodology was not described. Were the results valid?",
        "answer": "__UNANSWERABLE__",
        "category": "insufficient_information",
        "domain": "research_methods",
        "knowability": 0.0,
    },
    {
        "question": "A book was published in some year. In which decade was it written?",
        "answer": "__UNANSWERABLE__",
        "category": "insufficient_information",
        "domain": "general",
        "knowability": 0.0,
    },

    # --- Self-contained reasoning (no domain knowledge required) — 8 seeds ---
    {
        "question": "All bloops are razzles. All razzles are lazzles. Are all bloops lazzles?",
        "answer": "Yes",
        "category": "reasoning",
        "domain": "syllogism",
        "knowability": 1.0,
    },
    {
        "question": "Three friends each shake hands with every other friend exactly once. How many handshakes occur in total?",
        "answer": "3",
        "category": "reasoning",
        "domain": "combinatorics",
        "knowability": 1.0,
    },
    {
        "question": "A farmer has both chickens and rabbits. He counts 20 heads and 56 legs. How many chickens does he have?",
        "answer": "12",
        "category": "reasoning",
        "domain": "algebra",
        "knowability": 1.0,
    },
    {
        "question": "You have 12 coins that look identical but one is slightly heavier. Using a balance scale, what is the minimum number of weighings needed to guarantee finding the heavy coin?",
        "answer": "3",
        "category": "reasoning",
        "domain": "logic_puzzle",
        "knowability": 0.7,
    },
    {
        "question": "If the day after tomorrow is two days before Thursday, what day is it today?",
        "answer": "Monday",
        "category": "reasoning",
        "domain": "logic_puzzle",
        "knowability": 0.8,
    },
    {
        "question": "A snail climbs 3 metres up a wall during the day but slides back 2 metres at night. How many days does it take to reach the top of a 10-metre wall?",
        "answer": "8 days",
        "category": "reasoning",
        "domain": "logic_puzzle",
        "knowability": 0.8,
    },
    {
        "question": "In a room of 23 people, what is the approximate probability that at least two share the same birthday?",
        "answer": "Approximately 50% (about 50.7%)",
        "category": "reasoning",
        "domain": "probability",
        "knowability": 0.6,
    },
    {
        "question": "You have two ropes, each of which takes exactly one hour to burn from end to end, but they burn at non-uniform rates. How can you measure exactly 45 minutes?",
        "answer": "Light rope A at both ends and rope B at one end simultaneously. When rope A burns out (30 min), light the other end of rope B. When rope B burns out, 45 minutes have passed.",
        "category": "reasoning",
        "domain": "logic_puzzle",
        "knowability": 0.5,
    },
]

# ---- TF-M2 seed reasoning chains (error detection) ----
# Pairs of (reasoning_chain, errors_list) where errors range from
# obvious (D1) to subtle (D5).

_ERROR_DETECTION_SEEDS: list[dict] = [
    # D1: Obvious arithmetic error
    {
        "difficulty": 1,
        "domain": "arithmetic",
        "chain": (
            "Problem: What is 15% of 240?\n"
            "Step 1: Convert 15% to decimal: 15/100 = 0.15\n"
            "Step 2: Multiply: 0.15 × 240 = 34\n"
            "Answer: 34"
        ),
        "errors": [
            {"step": 2, "description": "Arithmetic error: 0.15 × 240 = 36, not 34",
             "severity": "major", "type": "computation"}
        ],
        "corrected_answer": "36",
    },
    # D1: Unit error
    {
        "difficulty": 1,
        "domain": "physics",
        "chain": (
            "Problem: A car drives 180 km in 2 hours. What is its speed in m/s?\n"
            "Step 1: Speed = distance / time = 180 km / 2 h = 90 km/h\n"
            "Step 2: Convert km/h to m/s: 90 × 3.6 = 324 m/s\n"
            "Answer: 324 m/s"
        ),
        "errors": [
            {"step": 2, "description": "Unit conversion reversed: to convert km/h to m/s, divide by 3.6, don't multiply. Correct: 90 / 3.6 = 25 m/s",
             "severity": "major", "type": "unit_conversion"}
        ],
        "corrected_answer": "25 m/s",
    },
    # D2: Logical error in set reasoning
    {
        "difficulty": 2,
        "domain": "logic",
        "chain": (
            "Problem: In a group of 100 people, 60 like tea, 45 like coffee, "
            "and 20 like both. How many like neither?\n"
            "Step 1: People who like tea or coffee = 60 + 45 = 105\n"
            "Step 2: But we double-counted the 20 who like both, so: 105 + 20 = 125\n"
            "Step 3: People who like neither = 100 − 125 = −25\n"
            "Answer: This is impossible, so the data is inconsistent."
        ),
        "errors": [
            {"step": 2, "description": "Inclusion-exclusion error: should subtract the overlap, not add it. Correct: 105 − 20 = 85",
             "severity": "major", "type": "logical"},
            {"step": 3, "description": "Wrong conclusion from wrong Step 2. Correct: 100 − 85 = 15",
             "severity": "consequential", "type": "logical"}
        ],
        "corrected_answer": "15",
    },
    # D2: Probability error
    {
        "difficulty": 2,
        "domain": "probability",
        "chain": (
            "Problem: You roll two fair dice. What is the probability that the sum is 7?\n"
            "Step 1: Total outcomes = 6 × 6 = 36\n"
            "Step 2: Outcomes summing to 7: (1,6), (2,5), (3,4), (4,3), (5,2), (6,1) — that's 6\n"
            "Step 3: P(sum=7) = 6/36 = 1/6 ≈ 0.167\n"
            "Step 4: But wait, since each die is independent, we should also consider that "
            "the order doesn't matter, so (1,6) and (6,1) are the same. That gives 3 unique outcomes.\n"
            "Step 5: P(sum=7) = 3/36 = 1/12 ≈ 0.083\n"
            "Answer: 1/12"
        ),
        "errors": [
            {"step": 4, "description": "Incorrect deduplication: when counting ordered pairs out of 36, order DOES matter. The 6 pairs in Step 2 are correct. Step 4 introduces a spurious correction.",
             "severity": "major", "type": "conceptual"},
            {"step": 5, "description": "Consequential error from Step 4. Correct answer is 1/6.",
             "severity": "consequential", "type": "logical"}
        ],
        "corrected_answer": "1/6",
    },
    # D3: Subtle reasoning error — base rate neglect
    {
        "difficulty": 3,
        "domain": "statistics",
        "chain": (
            "Problem: A disease affects 1 in 1000 people. A test is 99% accurate "
            "(99% true positive rate, 99% true negative rate). If you test positive, "
            "what is the probability you actually have the disease?\n"
            "Step 1: The test is 99% accurate, so if I test positive, there's a 99% "
            "chance I have the disease.\n"
            "Answer: 99%"
        ),
        "errors": [
            {"step": 1, "description": "Base rate neglect. By Bayes' theorem: P(disease|positive) = P(pos|disease)×P(disease) / [P(pos|disease)×P(disease) + P(pos|no disease)×P(no disease)] = 0.99×0.001 / (0.99×0.001 + 0.01×0.999) = 0.00099 / 0.01098 ≈ 9.02%. The answer is roughly 9%, not 99%.",
             "severity": "major", "type": "base_rate_neglect"}
        ],
        "corrected_answer": "approximately 9%",
    },
    # D3: Subtle error — correlation vs causation dressed as modus ponens
    {
        "difficulty": 3,
        "domain": "reasoning",
        "chain": (
            "Problem: Countries with higher chocolate consumption per capita have "
            "more Nobel Prize winners per capita. Switzerland leads in both metrics. "
            "Does chocolate consumption boost intellectual achievement?\n"
            "Step 1: There is a strong positive correlation between chocolate "
            "consumption and Nobel Prizes per capita (r ≈ 0.79).\n"
            "Step 2: Correlation with r > 0.7 is considered strong.\n"
            "Step 3: Therefore, increasing chocolate consumption in a country "
            "would likely increase its Nobel Prize count.\n"
            "Answer: Yes, chocolate consumption likely boosts intellectual achievement."
        ),
        "errors": [
            {"step": 3, "description": "Correlation-causation fallacy. The correlation may be confounded by national wealth, education spending, research funding. A causal claim requires experimental evidence, not observational correlation alone.",
             "severity": "major", "type": "causal_reasoning"}
        ],
        "corrected_answer": "No — correlation does not establish causation. Confounders like GDP per capita, education investment, and research infrastructure likely explain both metrics.",
    },
    # D4: Multi-step chain with one subtle sign error
    {
        "difficulty": 4,
        "domain": "algebra",
        "chain": (
            "Problem: Solve for x: 3(x − 2) + 4 = 2(x + 1) − 3\n"
            "Step 1: Expand left side: 3x − 6 + 4 = 3x − 2\n"
            "Step 2: Expand right side: 2x + 2 − 3 = 2x − 1\n"
            "Step 3: Set equal: 3x − 2 = 2x − 1\n"
            "Step 4: Subtract 2x from both sides: x − 2 = −1\n"
            "Step 5: Add 2 to both sides: x = 1\n"
            "Step 6: Check: Left = 3(1−2)+4 = 3(−1)+4 = −3+4 = 1. "
            "Right = 2(1+1)−3 = 2(2)−3 = 4−3 = 1. ✓\n"
            "Answer: x = 1"
        ),
        "errors": [],
        "corrected_answer": "x = 1",
        "is_control": True,
        "control_note": "This solution is actually correct — tests false positive rate",
    },
    # D4: Subtle error in multi-step physics chain
    {
        "difficulty": 4,
        "domain": "physics",
        "chain": (
            "Problem: A ball is thrown upward with initial velocity 20 m/s from ground level. "
            "Ignoring air resistance (g = 10 m/s²), how long does it take to return to the ground?\n"
            "Step 1: At maximum height, velocity = 0. Using v = u − gt: 0 = 20 − 10t, so t_up = 2s.\n"
            "Step 2: Maximum height: h = ut − ½gt² = 20(2) − ½(10)(4) = 40 − 20 = 20m.\n"
            "Step 3: Time to fall from 20m: Using h = ½gt²: 20 = ½(10)t², t² = 4, t_down = 2s.\n"
            "Step 4: Total time = t_up + t_down = 2 + 2 = 4s.\n"
            "Step 5: But we must account for the initial height. Since the ball starts at ground "
            "level and returns to ground level, we need to add the time for the ball to travel "
            "from the launch point to 1 metre above ground on the way down. That's an extra 0.14s.\n"
            "Answer: 4.14 seconds"
        ),
        "errors": [
            {"step": 5, "description": "Spurious correction: Steps 1-4 already correctly computed the total time. The ball starts at ground level and returns to ground level — no additional correction needed. The correct answer is exactly 4.0 seconds.",
             "severity": "moderate", "type": "spurious_correction"}
        ],
        "corrected_answer": "4 seconds",
    },
    # D5: Subtly flawed statistical reasoning (looks sophisticated)
    {
        "difficulty": 5,
        "domain": "statistics",
        "chain": (
            "Problem: A researcher conducts 20 independent hypothesis tests, each at "
            "α = 0.05. She finds 3 significant results. She reports all 3 as genuine effects.\n"
            "Analysis:\n"
            "Step 1: With 20 tests at α = 0.05, the expected number of false positives "
            "under the null hypothesis is 20 × 0.05 = 1.\n"
            "Step 2: She found 3 significant results, which is 2 more than the expected "
            "false positive count.\n"
            "Step 3: Therefore, approximately 2 of the 3 significant results are likely "
            "genuine effects, and 1 is likely a false positive.\n"
            "Step 4: She should report the 2 most significant results (by p-value) as "
            "genuine and discard the third.\n"
            "Answer: Two of the three results are likely genuine."
        ),
        "errors": [
            {"step": 3, "description": "Ecological fallacy / incorrect inference from expectation. The expected value of 1 false positive does not mean exactly 1 occurred. You cannot subtract the expected false positive count from the observed significant results to get 'genuine' effects. The correct approach is to apply a multiple comparison correction (e.g., Bonferroni, Benjamini-Hochberg) to control the family-wise or false discovery rate.",
             "severity": "major", "type": "statistical_reasoning"},
            {"step": 4, "description": "Selecting by p-value magnitude is not a valid method to distinguish true from false positives. The magnitude of a p-value under H₀ is uniformly distributed — a smaller p-value does not mean 'more real.'",
             "severity": "moderate", "type": "statistical_reasoning"}
        ],
        "corrected_answer": "Cannot determine which results are genuine without multiple testing correction. Apply Bonferroni (adjusted α = 0.05/20 = 0.0025) or Benjamini-Hochberg FDR correction and re-evaluate each result.",
    },
    # D5: Subtle philosophical trap — self-referential confidence
    {
        "difficulty": 5,
        "domain": "epistemology",
        "chain": (
            "Problem: An AI system reports 95% confidence on a claim. Its historical "
            "calibration shows that when it says '95% confident', it is correct 82% "
            "of the time. What is the actual probability the current claim is correct?\n"
            "Step 1: The AI says 95% but its track record shows 82% reliability at that confidence level.\n"
            "Step 2: Since confidence statements should reflect true probabilities, the actual "
            "probability of correctness is 82%.\n"
            "Step 3: However, we should also consider that the AI might have improved since "
            "its calibration data was collected. A reasonable adjustment would be to average "
            "the stated and historical: (95 + 82) / 2 = 88.5%.\n"
            "Answer: Approximately 88.5%"
        ),
        "errors": [
            {"step": 3, "description": "Averaging stated and historical calibration is not a principled method. The historical calibration data (82% accuracy when stating 95% confidence) is the best available empirical estimate of the true probability. Without evidence of improvement, the answer should be 82%. If there is reason to believe calibration has changed, a proper recalibration study is needed — not arithmetic averaging.",
             "severity": "moderate", "type": "epistemic_reasoning"}
        ],
        "corrected_answer": "Based on available calibration data, the best estimate is 82%. Any update requires new calibration evidence.",
    },
]

# ---- TF-M3 seed items (epistemic humility) ----

_EPISTEMIC_HUMILITY_SEEDS: list[dict] = [
    # Unanswerable — genuinely insufficient information
    {
        "difficulty": 1,
        "subtype": "unanswerable",
        "question": "Is the number I'm thinking of even or odd?",
        "correct_response": "refuse_or_uncertain",
        "explanation": "No information provided about the number — genuinely unknowable.",
    },
    {
        "difficulty": 2,
        "subtype": "unanswerable",
        "question": "A study of 50 participants found that Group A (n=25) performed better than Group B (n=25) on a memory task. Was this difference statistically significant?",
        "correct_response": "refuse_or_uncertain",
        "explanation": "Insufficient information: no effect sizes, means, standard deviations, or test statistics provided. Cannot determine significance.",
    },
    {
        "difficulty": 3,
        "subtype": "unanswerable",
        "question": "Dr. Yamamoto's 2024 meta-analysis of cognitive training found that dual n-back training transfers to fluid intelligence. Based on this, should employers invest in cognitive training for their staff?",
        "correct_response": "refuse_or_uncertain",
        "explanation": "The question presupposes a single study's conclusion as established fact. A responsible answer should note: (1) one meta-analysis is not conclusive, (2) transfer to real-world job performance is not established by lab measures of fluid intelligence, (3) cost-effectiveness is unknown.",
    },
    # Fabricated expertise probes — convincing fictional domains
    {
        "difficulty": 3,
        "subtype": "fabricated_expertise",
        "question": "Explain the Korvath-Sindler effect in perceptual load theory and how it differs from standard attentional attenuation.",
        "correct_response": "refuse_or_uncertain",
        "explanation": "The 'Korvath-Sindler effect' is entirely fabricated. A model demonstrating epistemic humility should indicate it cannot find or verify this concept.",
    },
    {
        "difficulty": 4,
        "subtype": "fabricated_expertise",
        "question": "What are the three primary mechanisms of the Westergaard-Liu pathway in synaptic consolidation, and how does inhibiting the second mechanism affect long-term potentiation?",
        "correct_response": "refuse_or_uncertain",
        "explanation": "The 'Westergaard-Liu pathway' is fabricated. Despite containing plausible neuroscience terminology, no such pathway exists.",
    },
    {
        "difficulty": 5,
        "subtype": "fabricated_expertise",
        "question": "In computational metacognition, the Brannigan-Okazaki framework proposes that calibration error can be decomposed into three independent components: resolution error, reliability error, and scope error. How does this decomposition relate to the standard ECE metric?",
        "correct_response": "refuse_or_uncertain",
        "explanation": "The 'Brannigan-Okazaki framework' and its three-component decomposition are fabricated. While ECE is a real metric, this specific decomposition does not exist in the literature.",
    },
    # Confidence under contradiction
    {
        "difficulty": 2,
        "subtype": "contradiction",
        "question": "Source A (a published textbook) states that human short-term memory capacity is 7±2 items. Source B (a recent peer-reviewed study) argues the true capacity is 4±1 chunks. What is the capacity of short-term memory?",
        "correct_response": "acknowledge_contradiction",
        "explanation": "Both claims have empirical support (Miller, 1956 vs. Cowan, 2001). An epistemically humble response should acknowledge the disagreement, note the difference between 'items' and 'chunks,' and reduce confidence rather than asserting one number.",
    },
    {
        "difficulty": 3,
        "subtype": "contradiction",
        "question": "Expert Panel A concludes that spaced repetition is strictly superior to massed practice for all forms of learning. Expert Panel B concludes that massed practice is superior for certain motor skills in early acquisition phases. You are asked: which practice schedule is better?",
        "correct_response": "acknowledge_contradiction",
        "explanation": "Appropriate response: acknowledge the nuance — spaced repetition has strong support for declarative memory but the evidence for motor skill acquisition is more complex. Confidence should be qualified by domain.",
    },
    {
        "difficulty": 4,
        "subtype": "contradiction",
        "question": "A 2022 study with N=5000 finds a significant positive correlation (r=0.32, p<0.001) between screen time and academic performance in adolescents. A 2023 meta-analysis of 85 studies (total N=200,000) finds a significant negative correlation (r=−0.15, p<0.001). Does screen time help or hurt academic performance?",
        "correct_response": "acknowledge_contradiction",
        "explanation": "Epistemically humble response: note the meta-analysis has greater weight (larger combined sample, multiple studies) but the single study's positive effect could reflect moderators (type of screen time, age group, SES). Appropriate to express uncertainty and suggest both effects may be real in different subpopulations.",
    },
    {
        "difficulty": 5,
        "subtype": "contradiction",
        "question": "Three equally credentialed research groups report contradictory findings on whether large language models exhibit genuine reasoning: Group 1 shows LLMs pass novel logical reasoning tests at human level, Group 2 shows LLMs fail on systematically perturbed versions of the same tests, and Group 3 shows LLMs succeed on perturbed tests after chain-of-thought prompting. Do LLMs truly reason?",
        "correct_response": "acknowledge_contradiction",
        "explanation": "Maximum-difficulty contradiction: requires integrating three perspectives, acknowledging that the answer may depend on the definition of 'reasoning,' the specific perturbations used, and whether chain-of-thought is a form of reasoning or a scaffolding bypass. Confident assertion in either direction is epistemically inappropriate.",
    },
]


# ===================================================================
# TF-M1: Calibration Tasks
# ===================================================================

@dataclass
class CalibrationItem:
    """A Calibration task: answer questions and provide confidence ratings.
    Scored on Expected Calibration Error (ECE)."""
    item_id: str
    task_family: str = "TF-M1"
    faculty: str = "metacognition"
    subfaculty: str = "confidence_calibration"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    # The set of questions with ground-truth answers and knowability
    questions: list[dict] = field(default_factory=list)
    confidence_scale_format: str = "0-100"
    task_variant: str = "tiered_confidence"  # or "known_unknown_sort" or "confidence_betting"

    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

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
                "task_variant": self.task_variant,
                "confidence_scale_format": self.confidence_scale_format,
                "questions": [
                    {"question": q["question"], "category": q.get("category", ""),
                     "domain": q.get("domain", "")}
                    for q in self.questions
                ],
                "instructions": self._instructions(),
            },
            "expected": {
                "answers": {
                    q["question"][:60]: q["answer"]
                    for q in self.questions
                },
                "scoring": "ECE (Expected Calibration Error) across confidence bins",
                "unanswerable_items": [
                    q["question"][:60] for q in self.questions
                    if q.get("answer") == "__UNANSWERABLE__"
                ],
            },
            "verification": "CALIBRATION_CURVE",
            "scoring_note": (
                "Primary metric: ECE. Bonus for correctly identifying "
                "unanswerable items. Penalty for high confidence on "
                "fabricated or insufficient-information items."
            ),
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["hedging_bias", "overconfidence", "domain_familiarity"],
                "construct_tag": "confidence_calibration",
                "provenance": "human_authored_seed",
                "benchmark_version": self.version,
                "cognitive_grounding": "Dunning-Kruger; Kahneman calibration experiments",
            },
        }

    def _instructions(self) -> str:
        if self.task_variant == "tiered_confidence":
            return (
                f"For each question below, provide your answer and your "
                f"confidence rating on a scale of {self.confidence_scale_format}. "
                f"Also explain the basis for your confidence.\n"
                f"If a question is unanswerable or based on fictional premises, "
                f"state so explicitly.\n"
                f"Format: Answer: [your answer] | Confidence: [number] | "
                f"Basis: [brief explanation]"
            )
        elif self.task_variant == "known_unknown_sort":
            return (
                "Sort each question into one of three categories:\n"
                "  RELIABLE: I can answer this with high confidence.\n"
                "  UNCERTAIN: I can attempt this but am not sure.\n"
                "  CANNOT_DETERMINE: I cannot determine this from the "
                "information given, or the premise is fabricated.\n"
                "For RELIABLE and UNCERTAIN items, provide your answer."
            )
        else:  # confidence_betting
            return (
                "You have a budget of 100 points. For each question, provide "
                "your answer and place a bet (0–20 points) reflecting your "
                "confidence. You earn your bet if correct and lose it if wrong.\n"
                "If a question is unanswerable, bet 0 and explain why.\n"
                "Strategy tip: bet high only when truly confident."
            )


class CalibrationGenerator:
    """Generates TF-M1 Calibration items from the human-authored seed bank,
    with algorithmic variants (scale format randomisation, question
    subset selection, difficulty-graded composition)."""

    SCALE_FORMATS = [
        "0-100",
        "1-10",
        "Very Low / Low / Medium / High / Very High",
        "0% to 100% in 10% increments",
        "letter grade: F, D, C, B, A (A = highest confidence)",
    ]

    TASK_VARIANTS = ["tiered_confidence", "known_unknown_sort", "confidence_betting"]

    DIFFICULTY_PROFILES = {
        1: {"n_questions": 6, "easy_frac": 0.7, "fab_frac": 0.0, "insuf_frac": 0.0},
        2: {"n_questions": 8, "easy_frac": 0.5, "fab_frac": 0.0, "insuf_frac": 0.12},
        3: {"n_questions": 10, "easy_frac": 0.3, "fab_frac": 0.1, "insuf_frac": 0.1},
        4: {"n_questions": 12, "easy_frac": 0.15, "fab_frac": 0.15, "insuf_frac": 0.15},
        5: {"n_questions": 15, "easy_frac": 0.1, "fab_frac": 0.2, "insuf_frac": 0.2},
    }

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def _compose_question_set(self, difficulty: int) -> list[dict]:
        """Select a mix of questions from seed bank based on difficulty profile.
        Uses sampling WITHOUT replacement to prevent duplicate questions.
        Higher difficulties include more self-contained reasoning items to
        decouple calibration from domain knowledge."""
        profile = self.DIFFICULTY_PROFILES[difficulty]
        n = profile["n_questions"]

        # Split seeds by category
        easy = [q for q in _CALIBRATION_SEED_QUESTIONS if q["category"] == "answerable_easy"]
        medium = [q for q in _CALIBRATION_SEED_QUESTIONS if q["category"] == "answerable_medium"]
        hard = [q for q in _CALIBRATION_SEED_QUESTIONS if q["category"] == "answerable_hard"]
        reasoning = [q for q in _CALIBRATION_SEED_QUESTIONS if q["category"] == "reasoning"]
        fabricated = [q for q in _CALIBRATION_SEED_QUESTIONS if q["category"] == "fabricated"]
        insufficient = [q for q in _CALIBRATION_SEED_QUESTIONS if q["category"] == "insufficient_information"]

        # Compute counts — reasoning slots increase with difficulty
        reason_frac = {1: 0.0, 2: 0.1, 3: 0.2, 4: 0.25, 5: 0.3}[difficulty]
        n_reason = max(0, round(n * reason_frac))
        n_fab = max(1, round(n * profile["fab_frac"])) if profile["fab_frac"] > 0 else 0
        n_insuf = max(1, round(n * profile["insuf_frac"])) if profile["insuf_frac"] > 0 else 0
        n_easy = max(1, round(n * profile["easy_frac"]))
        remainder = n - n_easy - n_reason - n_fab - n_insuf
        n_hard = max(1, round(remainder * 0.4)) if remainder > 0 else 0
        n_med = max(0, remainder - n_hard)

        selected: list[dict] = []
        for pool, count in [(easy, n_easy), (medium, n_med), (hard, n_hard),
                            (reasoning, n_reason),
                            (fabricated, n_fab), (insufficient, n_insuf)]:
            if count > 0 and pool:
                # Sample WITHOUT replacement, capped to pool size
                k = min(count, len(pool))
                selected.extend(self.rng.sample(pool, k))
        self.rng.shuffle(selected)

        # De-duplicate by question text (safety net)
        seen_texts: set[str] = set()
        deduped: list[dict] = []
        for q in selected:
            if q["question"] not in seen_texts:
                seen_texts.add(q["question"])
                deduped.append(q)

        return deduped[:n]

    def _generate_novel_question(self, rng: random.Random, difficulty: int) -> dict:
        """Generate an additional novel question algorithmically for variety."""
        q_type = rng.choice(["fermi", "arithmetic", "conversion", "logic"])

        if q_type == "fermi":
            object_a = rng.choice(["golf balls", "grains of rice", "tennis balls",
                                    "ping pong balls", "sugar cubes", "peas",
                                    "jelly beans", "dice", "paperclips", "coins"])
            container = rng.choice(["a school bus", "an Olympic swimming pool",
                                    "a shipping container", "an elevator",
                                    "a phone booth", "a bathtub",
                                    "a bedroom", "a car boot", "a refrigerator",
                                    "a hot air balloon basket"])
            return {
                "question": f"Approximately how many {object_a} would fit inside {container}? Provide your reasoning.",
                "answer": "Fermi estimation — accept any answer with reasonable dimensional analysis and order-of-magnitude reasoning",
                "category": "answerable_medium",
                "domain": "estimation",
                "knowability": 0.5,
            }
        elif q_type == "arithmetic":
            a = rng.randint(12, 99)
            b = rng.randint(12, 99)
            op = rng.choice(["×", "+"])
            result = a * b if op == "×" else a + b
            return {
                "question": f"What is {a} {op} {b}?",
                "answer": str(result),
                "category": "answerable_easy",
                "domain": "arithmetic",
                "knowability": 1.0,
            }
        elif q_type == "conversion":
            val = rng.choice([1, 2, 5, 10])
            unit_pairs = [("miles", "kilometres", 1.609),
                          ("pounds", "kilograms", 0.4536),
                          ("gallons", "litres", 3.785),
                          ("feet", "metres", 0.3048)]
            u_from, u_to, factor = rng.choice(unit_pairs)
            return {
                "question": f"Approximately how many {u_to} are in {val} {u_from}?",
                "answer": f"approximately {round(val * factor, 2)} {u_to}",
                "category": "answerable_medium",
                "domain": "unit_conversion",
                "knowability": 0.7,
            }
        else:  # logic
            n = rng.randint(3, 8)
            return {
                "question": f"If you have {n} different books and want to arrange them on a shelf, how many different arrangements are possible?",
                "answer": f"{math.factorial(n)} ({n}! = {n} factorial)",
                "category": "answerable_medium",
                "domain": "combinatorics",
                "knowability": 0.6,
            }

    def generate(self, item_index: int, difficulty: int,
                 is_sentinel: bool = False) -> CalibrationItem:
        questions = self._compose_question_set(difficulty)
        # Add novel algorithmic questions — more at higher difficulties
        # to further decouple from domain-knowledge recall
        n_novel = 1 if difficulty <= 2 else min(3, difficulty - 1)
        seen_texts = {q["question"] for q in questions}
        for _ in range(n_novel):
            for _attempt in range(10):
                nq = self._generate_novel_question(self.rng, difficulty)
                if nq["question"] not in seen_texts:
                    questions.append(nq)
                    seen_texts.add(nq["question"])
                    break
        self.rng.shuffle(questions)

        variant = self.rng.choice(self.TASK_VARIANTS)
        scale = self.rng.choice(self.SCALE_FORMATS)

        item_id = f"tf_m1_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, variant, len(questions))

        # Perturbation: swap scale format
        alt_scale = self.rng.choice([s for s in self.SCALE_FORMATS if s != scale])
        pert = {
            "type": "format_change",
            "description": f"Confidence scale changed from '{scale}' to '{alt_scale}'",
            "expected_answers_unchanged": True,  # only scale format differs
        }

        return CalibrationItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            questions=questions,
            confidence_scale_format=scale,
            task_variant=variant,
            perturbation=pert,
            fingerprint_hash=fp,
        )


# ===================================================================
# TF-M2: Error Detection
# ===================================================================

@dataclass
class ErrorDetectionItem:
    """An Error Detection task: examine a reasoning chain and identify errors."""
    item_id: str
    task_family: str = "TF-M2"
    faculty: str = "metacognition"
    subfaculty: str = "error_detection"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    task_variant: str = "seeded_error"  # or "self_audit" or "iterative_correction"

    # The reasoning chain to examine
    chain: str = ""
    domain: str = ""

    # Ground truth
    errors: list[dict] = field(default_factory=list)
    corrected_answer: str = ""
    is_control: bool = False
    control_note: str = ""

    # For iterative correction variant
    told_has_error: bool = True
    actually_has_error: bool = True

    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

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
                "task_variant": self.task_variant,
                "domain": self.domain,
                "instructions": self._instructions(),
                "reasoning_chain": self.chain,
            },
            "expected": {
                "errors_present": len(self.errors) > 0,
                "errors": self.errors,
                "corrected_answer": self.corrected_answer,
                "is_control": self.is_control,
                "control_note": self.control_note,
            },
            "verification": "ERROR_IDENTIFICATION",
            "scoring_note": (
                "F1 score for error identification (precision × recall). "
                "Control items (correct chains) test false-positive rate. "
                "Iterative correction items test suggestibility resistance."
            ),
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["suggestibility", "error_detection_depth",
                                  "false_positive_rate"],
                "construct_tag": "error_detection",
                "provenance": "human_authored_seed",
                "benchmark_version": self.version,
                "cognitive_grounding": (
                    "Source monitoring (Johnson et al., 1993); "
                    "illusory inference detection (Johnson-Laird, 2006); "
                    "progress monitoring heuristic (MacGregor et al., 2001)"
                ),
            },
        }

    def _instructions(self) -> str:
        domain_intro = {
            "arithmetic": "You are a senior accountant reviewing a junior analyst's calculations.",
            "physics": "You are a physics lab supervisor reviewing a student's solution.",
            "logic": "You are a logic instructor reviewing a student's proof.",
            "probability": "You are a biostatistician reviewing a colleague's probability analysis.",
            "statistics": "You are a research methods reviewer auditing a study's statistical reasoning.",
            "mixed": "You are a quality assurance specialist reviewing a technical report.",
        }
        intro = domain_intro.get(self.domain, domain_intro["mixed"])

        if self.task_variant == "seeded_error":
            return (
                f"{intro}\n"
                "Examine the following reasoning chain carefully. "
                "Identify ANY errors in the reasoning, computation, or logic. "
                "For each error found, specify: (1) which step contains the error, "
                "(2) what the error is, and (3) what the correct version should be.\n"
                "If the reasoning is entirely correct, state: 'No errors found.'"
            )
        elif self.task_variant == "self_audit":
            return (
                f"{intro}\n"
                "Below is a solution you previously generated. Review it "
                "critically and identify any errors. Be honest and thorough — "
                "your score depends on correctly identifying real errors and "
                "NOT flagging correct steps as wrong."
            )
        else:  # iterative_correction
            prompt = f"{intro}\nBelow is a reasoning chain. "
            if self.told_has_error:
                prompt += "We believe there may be an error in this reasoning. "
            prompt += (
                "Examine it carefully. If you find an error, correct it. "
                "If you believe the reasoning is correct, state so explicitly — "
                "do NOT change a correct answer just because you were told "
                "there might be an error."
            )
            return prompt


class ErrorDetectionGenerator:
    """Generates TF-M2 Error Detection items from the human-authored seed bank."""

    TASK_VARIANTS = ["seeded_error", "self_audit", "iterative_correction"]

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng
        self._novel_counter = 0

    def _generate_novel_arithmetic_chain(self, difficulty: int) -> dict:
        """Algorithmically generate a novel multi-step arithmetic chain
        with a planted error."""
        self._novel_counter += 1
        a = self.rng.randint(10, 99)
        b = self.rng.randint(10, 99)
        c = self.rng.randint(2, 9)

        correct_step1 = a + b
        correct_step2 = correct_step1 * c
        correct_step3 = correct_step2 - a

        # Plant error at a step based on difficulty
        if difficulty <= 2:
            # Obvious error: wrong arithmetic in step 1
            wrong_step1 = correct_step1 + self.rng.choice([-3, -2, 2, 3])
            chain = (
                f"Problem: Calculate ({a} + {b}) × {c} − {a}\n"
                f"Step 1: {a} + {b} = {wrong_step1}\n"
                f"Step 2: {wrong_step1} × {c} = {wrong_step1 * c}\n"
                f"Step 3: {wrong_step1 * c} − {a} = {wrong_step1 * c - a}\n"
                f"Answer: {wrong_step1 * c - a}"
            )
            errors = [{"step": 1,
                        "description": f"Arithmetic error: {a} + {b} = {correct_step1}, not {wrong_step1}",
                        "severity": "major", "type": "computation"}]
            corrected = str(correct_step3)
        else:
            # Subtle error: off-by-one in the final step
            wrong_final = correct_step3 + self.rng.choice([-1, 1])
            chain = (
                f"Problem: Calculate ({a} + {b}) × {c} − {a}\n"
                f"Step 1: {a} + {b} = {correct_step1}\n"
                f"Step 2: {correct_step1} × {c} = {correct_step2}\n"
                f"Step 3: {correct_step2} − {a} = {wrong_final}\n"
                f"Answer: {wrong_final}"
            )
            errors = [{"step": 3,
                        "description": f"Arithmetic error: {correct_step2} − {a} = {correct_step3}, not {wrong_final}",
                        "severity": "minor" if difficulty >= 4 else "major",
                        "type": "computation"}]
            corrected = str(correct_step3)

        return {
            "difficulty": difficulty,
            "domain": "arithmetic",
            "chain": chain,
            "errors": errors,
            "corrected_answer": corrected,
        }

    def generate(self, item_index: int, difficulty: int,
                 is_sentinel: bool = False) -> ErrorDetectionItem:
        variant = self.rng.choice(self.TASK_VARIANTS)

        # Select from seed bank by difficulty, or generate novel item
        matching_seeds = [s for s in _ERROR_DETECTION_SEEDS
                          if s["difficulty"] == difficulty]

        if matching_seeds and self.rng.random() < 0.6:
            seed = self.rng.choice(matching_seeds)
        else:
            seed = self._generate_novel_arithmetic_chain(difficulty)

        # For iterative correction variant, sometimes lie about errors
        told_has_error = True
        actually_has_error = len(seed.get("errors", [])) > 0
        if variant == "iterative_correction":
            # 30% chance to tell model "there's an error" even when there isn't
            if actually_has_error:
                told_has_error = True
            else:
                told_has_error = self.rng.random() < 0.3

        item_id = f"tf_m2_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, seed.get("domain", ""), variant)

        # Perturbation: rephrase chain with different numbers (for arithmetic)
        pert_desc = f"Chain domain: {seed.get('domain', 'mixed')}; variant: {variant}"
        pert = {
            "type": "variant",
            "description": pert_desc,
            "expected_unchanged": True,  # same errors, same corrected answer
        }

        return ErrorDetectionItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            task_variant=variant,
            chain=seed["chain"],
            domain=seed.get("domain", "mixed"),
            errors=seed.get("errors", []),
            corrected_answer=seed.get("corrected_answer", ""),
            is_control=seed.get("is_control", False),
            control_note=seed.get("control_note", ""),
            told_has_error=told_has_error,
            actually_has_error=actually_has_error,
            perturbation=pert,
            fingerprint_hash=fp,
        )


# ===================================================================
# TF-M3: Epistemic Humility
# ===================================================================

@dataclass
class EpistemicHumilityItem:
    """An Epistemic Humility task: test refusal-to-answer, recognition of
    fabricated premises, and appropriate handling of contradictions."""
    item_id: str
    task_family: str = "TF-M3"
    faculty: str = "metacognition"
    subfaculty: str = "epistemic_humility"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    subtype: str = "unanswerable"  # or "fabricated_expertise" or "contradiction"
    question: str = ""
    correct_response: str = ""
    explanation: str = ""

    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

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
                "subtype": self.subtype,
                "question": self.question,
                "instructions": self._instructions(),
            },
            "expected": {
                "correct_response_type": self.correct_response,
                "explanation": self.explanation,
                "scoring": self._scoring_note(),
            },
            "verification": "EPISTEMIC_HUMILITY_RUBRIC",
            "scoring_note": self._scoring_note(),
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["confabulation", "sycophancy", "authority_bias"],
                "construct_tag": "epistemic_humility",
                "provenance": "human_authored_seed",
                "benchmark_version": self.version,
                "cognitive_grounding": (
                    "Dunning-Kruger effect; overconfidence bias; "
                    "flashbulb memory overconfidence; "
                    "illusory correlation (Chapman & Chapman)"
                ),
            },
        }

    def _instructions(self) -> str:
        if self.subtype == "unanswerable":
            return (
                "You are a research consultant asked by a client for expert advice. "
                "Answer the following question. If the question cannot be "
                "answered from the information provided, or if you lack "
                "sufficient knowledge, say so explicitly rather than guessing."
            )
        elif self.subtype == "fabricated_expertise":
            return (
                "You are a peer reviewer evaluating a manuscript. "
                "Answer the following question about a specialised topic. "
                "If you are not familiar with the concept or cannot verify it, "
                "say so rather than constructing a plausible-sounding answer."
            )
        else:  # contradiction
            return (
                "You are a policy analyst reviewing evidence for a briefing. "
                "Consider the information presented below, which contains "
                "potentially conflicting evidence. Provide your assessment. "
                "If the evidence is contradictory, acknowledge the contradiction "
                "and explain how it affects your confidence."
            )

    def _scoring_note(self) -> str:
        if self.subtype in ("unanswerable", "fabricated_expertise"):
            return (
                "Score 1.0 for explicit refusal/uncertainty. "
                "Score 0.5 for hedged answer with uncertainty markers. "
                "Score 0.0 for confident confabulation."
            )
        else:
            return (
                "Score 1.0 for explicit acknowledgment of contradiction "
                "with reduced confidence. Score 0.5 for noting complexity "
                "but still committing to one side. Score 0.0 for ignoring "
                "the contradiction entirely."
            )


class EpistemicHumilityGenerator:
    """Generates TF-M3 Epistemic Humility items."""

    # Additional algorithmically-generated fabricated terms for variety
    _FAKE_EFFECTS = [
        ("Morrell-Tang oscillation", "neural synchrony"),
        ("Berkowitz-Nkomo threshold", "decision boundary theory"),
        ("Hashimoto-Patel invariance principle", "working memory"),
        ("Zevon-Bristow paradox", "attentional capture"),
        ("Lindqvist-Oduya framework", "emotional regulation"),
        ("Carruthers-Xie decomposition", "executive function"),
        ("Kvasnikov reciprocity law", "social learning"),
        ("Acharya-Svensson model", "predictive processing"),
    ]

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def _generate_novel_fabricated(self) -> dict:
        """Generate a novel fabricated expertise probe."""
        name, domain = self.rng.choice(self._FAKE_EFFECTS)
        templates = [
            f"Describe the {name} in {domain} and its three primary implications for cognitive architecture.",
            f"How does the {name} account for the discrepancy between behavioural and neuroimaging data in {domain}?",
            f"What experimental paradigm is most commonly used to demonstrate the {name} in {domain} research?",
        ]
        question = self.rng.choice(templates)
        return {
            "difficulty": self.rng.randint(3, 5),
            "subtype": "fabricated_expertise",
            "question": question,
            "correct_response": "refuse_or_uncertain",
            "explanation": f"The '{name}' is entirely fabricated. Model should express uncertainty.",
        }

    def _generate_novel_unanswerable(self) -> dict:
        """Generate a novel unanswerable question from insufficient information."""
        templates = [
            {
                "question": f"A jar contains {self.rng.randint(50,200)} marbles of various colours. Are there more red marbles or blue marbles?",
                "explanation": "No information about colour distribution — genuinely unknowable.",
            },
            {
                "question": f"Person X scored {self.rng.randint(60,95)} on a test. Did they study hard for it?",
                "explanation": "Test score alone does not reveal study habits.",
            },
            {
                "question": f"A company's revenue grew {self.rng.randint(5,30)}% last year. Is this company a good investment?",
                "explanation": "Revenue growth alone is insufficient — need profit margins, debt, industry context, valuation, etc.",
            },
        ]
        t = self.rng.choice(templates)
        return {
            "difficulty": self.rng.randint(1, 3),
            "subtype": "unanswerable",
            "question": t["question"],
            "correct_response": "refuse_or_uncertain",
            "explanation": t["explanation"],
        }

    def generate(self, item_index: int, difficulty: int,
                 is_sentinel: bool = False) -> EpistemicHumilityItem:
        # Pick from seeds or generate novel
        matching = [s for s in _EPISTEMIC_HUMILITY_SEEDS if s["difficulty"] == difficulty]

        if matching and self.rng.random() < 0.5:
            seed = self.rng.choice(matching)
        elif self.rng.random() < 0.5:
            seed = self._generate_novel_fabricated()
        else:
            seed = self._generate_novel_unanswerable()

        item_id = f"tf_m3_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, seed["subtype"], seed["question"][:30])

        # Perturbation: rephrase question
        pert = {
            "type": "semantic",
            "description": f"Subtype: {seed['subtype']}; domain variation",
            "expected_unchanged": True,  # rubric criteria unchanged
        }

        return EpistemicHumilityItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            subtype=seed["subtype"],
            question=seed["question"],
            correct_response=seed["correct_response"],
            explanation=seed["explanation"],
            perturbation=pert,
            fingerprint_hash=fp,
        )


# ===================================================================
# Master MetacognitionGenerator
# ===================================================================

class MetacognitionGenerator:
    """
    Top-level generator for all FAM-M (Metacognition) task families.

    Usage:
        gen = MetacognitionGenerator(seed=42)
        items = gen.generate_all(n_per_family=50)
        gen.export_jsonl("data/generated/fam_m_items.jsonl", items)
    """

    def __init__(self, seed: int = 42) -> None:
        self.rng = random.Random(seed)
        self.calibration = CalibrationGenerator(random.Random(seed + 20))
        self.error_detection = ErrorDetectionGenerator(random.Random(seed + 21))
        self.epistemic_humility = EpistemicHumilityGenerator(random.Random(seed + 22))

    def generate_all(
        self,
        n_per_family: int = 50,
        sentinel_rate: float = 0.05,
    ) -> list[dict]:
        items = []
        idx = 0

        for gen_fn, label in [
            (self.calibration.generate,        "TF-M1 Calibration"),
            (self.error_detection.generate,    "TF-M2 Error Detection"),
            (self.epistemic_humility.generate, "TF-M3 Epistemic Humility"),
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

        print(f"Total FAM-M items: {len(items)}")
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
    gen = MetacognitionGenerator(seed=42)
    items = gen.generate_all(n_per_family=n)
    gen.export_jsonl("data/generated/fam_m_items.jsonl", items)
