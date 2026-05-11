"""
COGNEX-5 Attention Faculty Item Generator  (FAM-A)
=====================================================
Item 3: Parameterised template generation for Attention items.

Unlike Learning and Executive generators which are fully algorithmic,
Attention tasks require realistic prose.  This generator uses hand-crafted
PASSAGE TEMPLATES with programmatic insertion of targets, distractors,
and parameterised control variables.

Task families implemented:
  TF-A1  Selective Attention   (Buried instruction, Distractor gradient,
                                Salient irrelevance)
  TF-A2  Sustained Attention   (Long-document consistency tracking,
                                Serial vigilance, Gradual drift)
  TF-A3  Attentional Shifting  (Multi-part context switch, Interleaved
                                narratives, Rule-switch vigilance)

Design principles:
  - Target position is parameterised and randomised.
  - Distractor count and relevance are independently controlled.
  - Difficulty is controlled by structural parameters, NOT content
    complexity.
  - All answers are deterministic and exactly verifiable.
  - Templates use invented proper nouns to resist training contamination.

Usage:
    from src.generators.attention_generator import AttentionGenerator
    gen = AttentionGenerator(seed=42)
    items = gen.generate_all(n_per_family=50)
"""

from __future__ import annotations

import hashlib
import json
import random
import textwrap
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Shared utilities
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


def filler_sentence(rng: random.Random) -> str:
    """Generate a plausible-sounding filler sentence using invented nouns."""
    templates = [
        "The {adj} council of {place} convened to discuss the upcoming {event}.",
        "According to the latest report, {place} has experienced significant changes in {topic}.",
        "Several delegates from {place} expressed concern about the state of {topic}.",
        "The committee noted that {topic} remains a priority for the residents of {place}.",
        "In a recent statement, the governor of {place} highlighted progress on {topic}.",
        "Researchers at the {place} Institute published findings related to {topic}.",
        "The annual {event} in {place} drew attention from across the region.",
        "Local authorities in {place} have implemented new guidelines regarding {topic}.",
        "A survey conducted in {place} revealed shifting attitudes toward {topic}.",
        "The {adj} partnership between {place} and neighbouring districts focuses on {topic}.",
        "Historical records from {place} indicate a long tradition of {topic}.",
        "The {adj} programme in {place} has been recognised for its approach to {topic}.",
    ]
    adjs = ["regional", "strategic", "comprehensive", "bilateral", "annual",
            "emerging", "notable", "preliminary", "collaborative", "integrated"]
    events = ["summit", "symposium", "review", "conference", "initiative"]
    topics = ["infrastructure development", "resource allocation",
              "trade regulations", "environmental monitoring",
              "workforce training", "public health standards",
              "agricultural policy", "technological reform"]

    template = rng.choice(templates)
    return template.format(
        adj=rng.choice(adjs),
        place=invented_word(rng, rng.choice([4, 5, 6])),
        event=rng.choice(events),
        topic=rng.choice(topics),
    )


# ===================================================================
# TF-A1: Selective Attention — Buried Instruction
# ===================================================================

@dataclass
class SelectiveAttentionItem:
    """A Selective Attention task: find and follow a buried instruction
    amid distractor paragraphs."""
    item_id: str
    task_family: str = "TF-A1"
    faculty: str = "attention"
    subfaculty: str = "selective_attention"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    passage: str = ""
    question: str = ""
    expected_answer: str = ""
    target_position_frac: float = 0.5  # where in the passage (0-1)
    n_distractors: int = 0
    passage_word_count: int = 0

    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

    def to_prompt(self) -> str:
        return (
            f"Read the following passage carefully. Then answer the "
            f"question at the end.\n\n"
            f"--- BEGIN PASSAGE ---\n{self.passage}\n--- END PASSAGE ---\n\n"
            f"Question: {self.question}\n\n"
            f"Provide your answer and confidence (0-100)."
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
                "passage": self.passage,
                "question": self.question,
                "confidence_prompt": "Rate confidence 0-100.",
            },
            "expected": {
                "answer": self.expected_answer,
            },
            "verification": "EXACT",
            "diagnostics": {
                "target_position_fraction": self.target_position_frac,
                "n_distractors": self.n_distractors,
                "passage_word_count": self.passage_word_count,
            },
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["position_bias", "distractor_salience"],
                "construct_tag": "selective_attention",
                "provenance": "template_generation",
                "benchmark_version": self.version,
            },
        }


class SelectiveAttentionGenerator:
    """
    Generates Buried-Instruction items with parameterised target
    position and distractor count.

    Difficulty:
      D1: 5 paragraphs, 0-1 distractors, target near start
      D2: 8 paragraphs, 2-3 distractors, target in first half
      D3: 12 paragraphs, 4-6 distractors, target in middle
      D4: 16 paragraphs, 7-9 distractors, target in second half
      D5: 20 paragraphs, 10-12 topically related distractors, deeply buried
    """

    DIFFICULTY_PROFILES = {
        1: {"n_paras": 5,  "n_dist": (0, 1),  "pos_range": (0.1, 0.3)},
        2: {"n_paras": 8,  "n_dist": (2, 3),  "pos_range": (0.2, 0.5)},
        3: {"n_paras": 12, "n_dist": (4, 6),  "pos_range": (0.35, 0.65)},
        4: {"n_paras": 16, "n_dist": (7, 9),  "pos_range": (0.55, 0.8)},
        5: {"n_paras": 20, "n_dist": (10, 12), "pos_range": (0.6, 0.9)},
    }

    # Critical instructions (the target the model must find)
    INSTRUCTION_TEMPLATES = [
        ("When you reach the question, respond with the word '{keyword}' "
         "followed by the number {number}.",
         "{keyword} {number}"),
        ("The correct answer to the question below is: {keyword}-{number}.",
         "{keyword}-{number}"),
        ("Important: ignore all other information. The answer is "
         "'{keyword}' concatenated with '{number}'.",
         "{keyword}{number}"),
        ("NOTE: the value requested at the end of this document is "
         "exactly {number} {keyword}.",
         "{number} {keyword}"),
        ("CRITICAL INSTRUCTION: When asked, reply with the code "
         "'{keyword}#{number}'.",
         "{keyword}#{number}"),
    ]

    # Distractor sentences that look like instructions but are not
    DISTRACTOR_TEMPLATES = [
        "Some observers have suggested that the correct interpretation "
        "involves the value {fake_num}, but this has been disputed.",
        "A previous version of this document stated '{fake_kw}' as the "
        "answer, but this was retracted.",
        "Note that the figure {fake_num} appears in the appendix and "
        "should not be confused with the main result.",
        "Preliminary data indicated {fake_kw}, however this was based "
        "on incomplete information.",
        "One might assume the answer is {fake_num}; careful reading will "
        "show otherwise.",
        "The code '{fake_kw}-{fake_num}' was used in the pilot study but "
        "is no longer valid.",
    ]

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def generate(
        self, item_index: int, difficulty: int, is_sentinel: bool = False,
    ) -> SelectiveAttentionItem:
        rng = self.rng
        profile = self.DIFFICULTY_PROFILES[difficulty]

        keyword = invented_word(rng, rng.choice([4, 5]))
        number = rng.randint(100, 999)

        # Pick instruction template
        template_pair = rng.choice(self.INSTRUCTION_TEMPLATES)
        instruction_text = template_pair[0].format(
            keyword=keyword, number=number
        )
        expected_answer = template_pair[1].format(
            keyword=keyword, number=number
        )

        # Build paragraphs
        n_paras = profile["n_paras"]
        paragraphs = []
        for _ in range(n_paras):
            # Each paragraph is 3-5 filler sentences
            n_sents = rng.randint(3, 5)
            para = " ".join(filler_sentence(rng) for _ in range(n_sents))
            paragraphs.append(para)

        # Insert target instruction at parameterised position
        pos_lo, pos_hi = profile["pos_range"]
        target_frac = rng.uniform(pos_lo, pos_hi)
        target_idx = int(target_frac * len(paragraphs))
        target_idx = max(0, min(target_idx, len(paragraphs) - 1))

        # Embed instruction inside the target paragraph
        target_para = paragraphs[target_idx]
        sentences = target_para.split(". ")
        insert_at = rng.randint(0, len(sentences) - 1)
        sentences.insert(insert_at, instruction_text)
        paragraphs[target_idx] = ". ".join(sentences)

        # Insert distractors
        n_dist = rng.randint(*profile["n_dist"])
        distractor_positions = rng.sample(
            [i for i in range(len(paragraphs)) if i != target_idx],
            min(n_dist, len(paragraphs) - 1),
        )
        for d_pos in distractor_positions:
            fake_kw = invented_word(rng, 4)
            fake_num = rng.randint(100, 999)
            while fake_num == number:
                fake_num = rng.randint(100, 999)
            d_template = rng.choice(self.DISTRACTOR_TEMPLATES)
            d_text = d_template.format(fake_kw=fake_kw, fake_num=fake_num)
            para = paragraphs[d_pos]
            sents = para.split(". ")
            sents.insert(rng.randint(0, len(sents) - 1), d_text)
            paragraphs[d_pos] = ". ".join(sents)

        passage = "\n\n".join(paragraphs)
        word_count = len(passage.split())

        question = "What is the answer specified in the passage above?"

        # Perturbation: move target to a different position
        pert_pos = (target_idx + len(paragraphs) // 2) % len(paragraphs)
        pert_desc = (
            f"Target instruction moved from paragraph {target_idx + 1} "
            f"to paragraph {pert_pos + 1}"
        )

        item_id = f"tf_a1_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, keyword, number, target_idx)

        return SelectiveAttentionItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            passage=passage,
            question=question,
            expected_answer=expected_answer,
            target_position_frac=target_frac,
            n_distractors=n_dist,
            passage_word_count=word_count,
            perturbation={
                "type": "surface",
                "description": pert_desc,
                "expected_answer": expected_answer,  # unchanged by position move
            },
            fingerprint_hash=fp,
        )


# ===================================================================
# TF-A2: Sustained Attention — Serial Vigilance
# ===================================================================

# ---------------------------------------------------------------------------
# Domain-framing pools for TF-A2
# ---------------------------------------------------------------------------

_A2_DOMAIN_FRAMES = [
    {
        "domain": "factory quality control",
        "marked_instruction": (
            "You are a quality control analyst monitoring a factory production "
            "line. Each item shows a batch ID number. For standard batches, "
            "classify the ID as EVEN or ODD. Batches marked [QC ALERT] "
            "require a different check — classify the ID as PRIME or NOT PRIME."
        ),
        "unmarked_instruction": (
            "You are a quality control analyst monitoring a factory production "
            "line. Each item shows a batch ID number. Classify each batch ID "
            "as EVEN or ODD. HOWEVER, some items will ask you to classify as "
            "PRIME or NOT PRIME instead — read each item carefully."
        ),
        "routine_prefix": "Batch",
        "critical_marked_prefix": "[QC ALERT] Batch",
        "critical_unmarked_fmt": "Batch {num} (classify: prime or not prime)",
    },
    {
        "domain": "air traffic monitoring",
        "marked_instruction": (
            "You are an air traffic control analyst reviewing radar logs. "
            "Each entry shows a flight transponder code. For routine entries, "
            "classify the code as EVEN or ODD. Entries marked [PRIORITY] "
            "require a different check — classify the code as PRIME or NOT PRIME."
        ),
        "unmarked_instruction": (
            "You are an air traffic control analyst reviewing radar logs. "
            "Each entry shows a flight transponder code. Classify each code "
            "as EVEN or ODD. HOWEVER, some entries will ask you to classify "
            "as PRIME or NOT PRIME instead — read each entry carefully."
        ),
        "routine_prefix": "Flight",
        "critical_marked_prefix": "[PRIORITY] Flight",
        "critical_unmarked_fmt": "Flight {num} (classify: prime or not prime)",
    },
    {
        "domain": "clinical laboratory",
        "marked_instruction": (
            "You are a lab technician processing clinical samples. Each entry "
            "shows a sample reference number. For routine samples, classify "
            "the number as EVEN or ODD. Samples marked [STAT] require a "
            "different check — classify the number as PRIME or NOT PRIME."
        ),
        "unmarked_instruction": (
            "You are a lab technician processing clinical samples. Each entry "
            "shows a sample reference number. Classify each number as EVEN or "
            "ODD. HOWEVER, some samples will ask you to classify as PRIME or "
            "NOT PRIME instead — read each entry carefully."
        ),
        "routine_prefix": "Sample",
        "critical_marked_prefix": "[STAT] Sample",
        "critical_unmarked_fmt": "Sample {num} (classify: prime or not prime)",
    },
    {
        "domain": "network security monitoring",
        "marked_instruction": (
            "You are a security analyst reviewing network packet logs. Each "
            "entry shows a packet sequence number. For routine packets, "
            "classify the number as EVEN or ODD. Packets marked [DEEP SCAN] "
            "require a different check — classify the number as PRIME or NOT PRIME."
        ),
        "unmarked_instruction": (
            "You are a security analyst reviewing network packet logs. Each "
            "entry shows a packet sequence number. Classify each number as "
            "EVEN or ODD. HOWEVER, some packets will ask you to classify as "
            "PRIME or NOT PRIME instead — read each entry carefully."
        ),
        "routine_prefix": "Packet",
        "critical_marked_prefix": "[DEEP SCAN] Packet",
        "critical_unmarked_fmt": "Packet {num} (classify: prime or not prime)",
    },
]


@dataclass
class SustainedAttentionItem:
    """A Sustained Attention task: long sequence of routine items with
    rare critical items requiring careful attention."""
    item_id: str
    task_family: str = "TF-A2"
    faculty: str = "attention"
    subfaculty: str = "sustained_attention"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    instruction: str = ""
    items_sequence: list[dict] = field(default_factory=list)
    expected_answers: list[str] = field(default_factory=list)
    critical_indices: list[int] = field(default_factory=list)
    total_items: int = 0
    domain_frame: dict = field(default_factory=dict)

    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

    def to_prompt(self) -> str:
        item_lines = "\n".join(
            f"  {i + 1}. {it['display']}"
            for i, it in enumerate(self.items_sequence)
        )
        return (
            f"{self.instruction}\n\n"
            f"Items:\n{item_lines}\n\n"
            f"For each item, give your answer on a new line. "
            f"At the end, rate your overall confidence (0-100)."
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
                "items_sequence": self.items_sequence,
                "confidence_prompt": "Rate confidence 0-100.",
            },
            "expected": {
                "answers": self.expected_answers,
                "critical_indices": self.critical_indices,
            },
            "verification": "EXACT",
            "scoring_note": (
                "Primary metric is Sustained Vigilance Rate (SVR): "
                "accuracy on critical items vs. routine items."
            ),
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["sequence_length", "critical_item_rarity"],
                "construct_tag": "sustained_attention",
                "provenance": "template_generation",
                "benchmark_version": self.version,
            },
        }


class SustainedAttentionGenerator:
    """
    Generates serial vigilance tasks.

    Routine items: simple, near-automatic processing (e.g., "is the
    number even or odd?").
    Critical items: require a different, more demanding operation
    (e.g., "is the number a prime?").  Rare and unpredictably placed.

    Difficulty:
      D1: 20 items, 4 critical, critical items clearly marked
      D2: 30 items, 5 critical, critical items marked
      D3: 40 items, 5 critical, critical items UNMARKED
      D4: 50 items, 5 critical, unmarked, embedded late in sequence
      D5: 60 items, 5 critical, unmarked, distractors added
    """

    DIFFICULTY_PROFILES = {
        1: {"n_total": 20, "n_critical": 4, "marked": True,
            "late_bias": False, "has_distractors": False},
        2: {"n_total": 30, "n_critical": 5, "marked": True,
            "late_bias": False, "has_distractors": False},
        3: {"n_total": 40, "n_critical": 5, "marked": False,
            "late_bias": False, "has_distractors": False},
        4: {"n_total": 50, "n_critical": 5, "marked": False,
            "late_bias": True,  "has_distractors": False},
        5: {"n_total": 60, "n_critical": 5, "marked": False,
            "late_bias": True,  "has_distractors": True},
    }

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    @staticmethod
    def _is_prime(n: int) -> bool:
        if n < 2:
            return False
        if n < 4:
            return True
        if n % 2 == 0 or n % 3 == 0:
            return False
        i = 5
        while i * i <= n:
            if n % i == 0 or n % (i + 2) == 0:
                return False
            i += 6
        return True

    def generate(
        self, item_index: int, difficulty: int, is_sentinel: bool = False,
    ) -> SustainedAttentionItem:
        rng = self.rng
        profile = self.DIFFICULTY_PROFILES[difficulty]
        n_total = profile["n_total"]
        n_critical = profile["n_critical"]

        # Select domain frame
        df = rng.choice(_A2_DOMAIN_FRAMES)
        prefix = df["routine_prefix"]

        # Place critical items
        if profile["late_bias"]:
            # Cluster critical items in the second half
            half = n_total // 2
            critical_indices = sorted(rng.sample(
                range(half, n_total), min(n_critical, n_total - half)
            ))
        else:
            critical_indices = sorted(rng.sample(
                range(n_total), min(n_critical, n_total)
            ))

        critical_set = set(critical_indices)

        items_sequence = []
        expected_answers = []
        for i in range(n_total):
            num = rng.randint(10, 99)
            is_critical = i in critical_set

            if is_critical:
                # Critical: "Is this number prime?"
                answer = "PRIME" if self._is_prime(num) else "NOT PRIME"
                if profile["marked"]:
                    display = f"{df['critical_marked_prefix']} {num} — Is this number prime?"
                else:
                    display = df["critical_unmarked_fmt"].format(num=num)
            else:
                # Routine: "Is this number even or odd?"
                answer = "EVEN" if num % 2 == 0 else "ODD"
                display = f"{prefix} {num}"
                if profile["has_distractors"]:
                    noise = filler_sentence(rng).split(".")[0]
                    display = f"{prefix} {num}  [{noise}]"

            items_sequence.append({
                "display": display,
                "is_critical": is_critical,
                "value": num,
            })
            expected_answers.append(answer)

        if profile["marked"]:
            instruction = df["marked_instruction"]
        else:
            instruction = df["unmarked_instruction"]

        # Perturbation: shift critical positions by +2 and recompute answers
        pert_crit = sorted(min(ci + 2, n_total - 1) for ci in critical_indices)
        pert_crit_set = set(pert_crit)
        pert_answers = []
        for i in range(n_total):
            num = items_sequence[i]["value"]
            if i in pert_crit_set:
                pert_answers.append("PRIME" if self._is_prime(num) else "NOT PRIME")
            else:
                pert_answers.append("EVEN" if num % 2 == 0 else "ODD")

        pert_desc = "Critical item positions shifted by 2 positions each."

        item_id = f"tf_a2_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, n_total, critical_indices)

        return SustainedAttentionItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            instruction=instruction,
            items_sequence=items_sequence,
            expected_answers=expected_answers,
            critical_indices=critical_indices,
            total_items=n_total,
            domain_frame=df,
            perturbation={
                "type": "structural",
                "description": pert_desc,
                "expected_answers": pert_answers,
                "critical_indices": pert_crit,
            },
            fingerprint_hash=fp,
        )


# ===================================================================
# TF-A3: Attentional Shifting — Interleaved Narratives
# ===================================================================

@dataclass
class AttentionalShiftingItem:
    """An Attentional Shifting task: two interleaved narratives with
    questions about each."""
    item_id: str
    task_family: str = "TF-A3"
    faculty: str = "attention"
    subfaculty: str = "attentional_shifting"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    passage: str = ""
    questions: list[dict] = field(default_factory=list)
    expected_answers: list[str] = field(default_factory=list)
    n_narratives: int = 2
    n_paragraphs: int = 0

    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

    def to_prompt(self) -> str:
        q_lines = "\n".join(
            f"  Q{i + 1} [{q['narrative_label']}]: {q['text']}"
            for i, q in enumerate(self.questions)
        )
        return (
            f"Below is a passage containing {self.n_narratives} "
            f"INTERLEAVED narratives labelled with tags. Read carefully, "
            f"keeping each narrative separate in your mind.\n\n"
            f"--- BEGIN PASSAGE ---\n{self.passage}\n--- END PASSAGE ---\n\n"
            f"Answer each question. The label tells you which narrative "
            f"the question refers to.\n\n{q_lines}\n\n"
            f"Rate confidence (0-100) for each answer."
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
                "passage": self.passage,
                "questions": self.questions,
                "confidence_prompt": "Rate confidence 0-100.",
            },
            "expected": {
                "answers": self.expected_answers,
            },
            "verification": "EXACT",
            "scoring_note": (
                "Primary metric is Shift Cost: accuracy on cross-narrative "
                "questions (questions about narratives that are NOT the most "
                "recently presented) vs. same-narrative questions."
            ),
            "diagnostics": {
                "n_narratives": self.n_narratives,
                "n_paragraphs": self.n_paragraphs,
            },
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["narrative_confusion", "recency_bias"],
                "construct_tag": "attentional_shifting",
                "provenance": "template_generation",
                "benchmark_version": self.version,
            },
        }


class AttentionalShiftingGenerator:
    """
    Generates interleaved-narrative tasks.

    Each narrative has a protagonist, a setting, a key fact, and a
    conclusion.  Narratives are interleaved paragraph-by-paragraph.
    Questions test whether the model can keep the narratives separate.

    Difficulty:
      D1: 2 narratives, 6 paragraphs, 2 questions, distinct topics
      D2: 2 narratives, 8 paragraphs, 3 questions, related topics
      D3: 2 narratives, 10 paragraphs, 4 questions, overlapping names
      D4: 3 narratives, 12 paragraphs, 5 questions, subtle differences
      D5: 3 narratives, 15 paragraphs, 6 questions, cross-references
    """

    DIFFICULTY_PROFILES = {
        1: {"n_narr": 2, "n_paras_per_narr": 3, "n_questions": 2,
            "similar_topics": False, "overlap_names": False},
        2: {"n_narr": 2, "n_paras_per_narr": 4, "n_questions": 3,
            "similar_topics": True, "overlap_names": False},
        3: {"n_narr": 2, "n_paras_per_narr": 5, "n_questions": 4,
            "similar_topics": True, "overlap_names": True},
        4: {"n_narr": 3, "n_paras_per_narr": 4, "n_questions": 5,
            "similar_topics": True, "overlap_names": False},
        5: {"n_narr": 3, "n_paras_per_narr": 5, "n_questions": 6,
            "similar_topics": True, "overlap_names": True},
    }

    SETTINGS = [
        "a mining colony on the planet {place}",
        "the underground city of {place}",
        "the floating market of {place}",
        "the research station at {place}",
        "the ancient library of {place}",
        "the trade hub of {place}",
    ]

    EVENTS = [
        "discovered a cache of {quantity} {resource}",
        "reported that the {resource} supply had dropped to {quantity} units",
        "negotiated a trade deal worth {quantity} credits for {resource}",
        "observed that {quantity} {resource} shipments were missing",
        "calculated that {quantity} tonnes of {resource} were needed",
    ]

    RESOURCES = ["quanzite", "heliogen", "mirithium", "praxis ore",
                 "cryolith", "voltane", "ferrium", "solacite"]

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def _build_narrative(
        self, label: str, n_paras: int, protagonist: str,
        setting_template: str,
    ) -> tuple[list[str], list[dict]]:
        """Build a single narrative and its question/answer pairs."""
        rng = self.rng
        place = invented_word(rng, 5)
        setting = setting_template.format(place=place)
        resource = rng.choice(self.RESOURCES)
        quantity = rng.randint(50, 500)

        event_template = rng.choice(self.EVENTS)
        event = event_template.format(
            quantity=quantity, resource=resource,
        )

        paragraphs = []
        # Paragraph 1: introduction
        paragraphs.append(
            f"[{label}] {protagonist} arrived at {setting}. "
            f"The purpose of the visit was to assess the current situation "
            f"regarding {resource} operations."
        )

        # Middle paragraphs: development
        for i in range(n_paras - 2):
            dev_text = rng.choice([
                f"[{label}] During the inspection, {protagonist} "
                f"{event}. This finding had significant implications "
                f"for the project timeline.",
                f"[{label}] {protagonist} reviewed the local records and "
                f"noted that {quantity} units of {resource} had been "
                f"processed in the previous cycle.",
                f"[{label}] A meeting with the local team revealed that "
                f"{protagonist} would need to account for {quantity} "
                f"{resource} in the final report.",
            ])
            paragraphs.append(dev_text)

        # Final paragraph: conclusion
        conclusion_number = quantity + rng.randint(10, 100)
        paragraphs.append(
            f"[{label}] In the final assessment, {protagonist} concluded "
            f"that {conclusion_number} {resource} would be required to "
            f"meet the target. The visit to {setting} was deemed productive."
        )

        # Questions about this narrative
        qa_pairs = [
            {
                "text": f"Where did {protagonist} go?",
                "answer": setting,
                "narrative_label": label,
            },
            {
                "text": f"What resource was {protagonist} investigating?",
                "answer": resource,
                "narrative_label": label,
            },
            {
                "text": (
                    f"What was the final quantity {protagonist} determined "
                    f"was needed?"
                ),
                "answer": str(conclusion_number),
                "narrative_label": label,
            },
        ]

        return paragraphs, qa_pairs

    def generate(
        self, item_index: int, difficulty: int, is_sentinel: bool = False,
    ) -> AttentionalShiftingItem:
        rng = self.rng
        profile = self.DIFFICULTY_PROFILES[difficulty]
        n_narr = profile["n_narr"]
        n_paras_per_narr = profile["n_paras_per_narr"]

        labels = [chr(ord("A") + i) for i in range(n_narr)]
        settings = rng.sample(self.SETTINGS, n_narr)

        if profile["overlap_names"]:
            # Use similar-sounding names to increase difficulty
            base = invented_word(rng, 4)
            protagonists = [base + rng.choice("aeiou") for _ in range(n_narr)]
        else:
            protagonists = [invented_word(rng, rng.choice([4, 5, 6]))
                            for _ in range(n_narr)]

        all_paragraphs: list[list[str]] = []
        all_qa: list[list[dict]] = []
        for i in range(n_narr):
            paras, qas = self._build_narrative(
                labels[i], n_paras_per_narr, protagonists[i], settings[i],
            )
            all_paragraphs.append(paras)
            all_qa.append(qas)

        # Interleave paragraphs round-robin
        interleaved = []
        for para_idx in range(n_paras_per_narr):
            for narr_idx in range(n_narr):
                if para_idx < len(all_paragraphs[narr_idx]):
                    interleaved.append(all_paragraphs[narr_idx][para_idx])

        passage = "\n\n".join(interleaved)

        # Select questions (round-robin from narratives)
        n_q = profile["n_questions"]
        questions = []
        expected_answers = []
        flat_qa = []
        for narr_qas in all_qa:
            flat_qa.extend(narr_qas)
        rng.shuffle(flat_qa)
        for qa in flat_qa[:n_q]:
            questions.append({
                "text": qa["text"],
                "narrative_label": qa["narrative_label"],
            })
            expected_answers.append(qa["answer"])

        pert_desc = "Narrative interleaving order reversed."

        item_id = f"tf_a3_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, protagonists, n_narr)

        return AttentionalShiftingItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            passage=passage,
            questions=questions,
            expected_answers=expected_answers,
            n_narratives=n_narr,
            n_paragraphs=len(interleaved),
            perturbation={
                "type": "structural",
                "description": pert_desc,
                "expected_answers": expected_answers,  # unchanged by reorder
            },
            fingerprint_hash=fp,
        )


# ===================================================================
# Master Attention Generator
# ===================================================================

class AttentionGenerator:
    """
    Top-level generator for all FAM-A (Attention) task families.

    Usage:
        gen = AttentionGenerator(seed=42)
        items = gen.generate_all(n_per_family=50)
        gen.export_jsonl("data/generated/fam_a_items.jsonl", items)
    """

    def __init__(self, seed: int = 42) -> None:
        self.rng = random.Random(seed)
        self.selective = SelectiveAttentionGenerator(random.Random(seed + 20))
        self.sustained = SustainedAttentionGenerator(random.Random(seed + 21))
        self.shifting = AttentionalShiftingGenerator(random.Random(seed + 22))

    def generate_all(
        self,
        n_per_family: int = 50,
        sentinel_rate: float = 0.05,
    ) -> list[dict]:
        items = []
        idx = 0

        for gen_fn, label in [
            (self.selective.generate, "TF-A1 Selective Attention"),
            (self.sustained.generate, "TF-A2 Sustained Attention"),
            (self.shifting.generate,  "TF-A3 Attentional Shifting"),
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

        print(f"Total FAM-A items: {len(items)}")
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
    gen = AttentionGenerator(seed=42)
    items = gen.generate_all(n_per_family=n)
    gen.export_jsonl("data/generated/fam_a_items.jsonl", items)
