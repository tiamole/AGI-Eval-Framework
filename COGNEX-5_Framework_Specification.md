# COGNEX-5: Cognitive Orchestra for General Intelligence — Nexus Evaluation across Five Faculties

## A Foundational Long-Horizon AGI Evaluation Framework

**Version:** 1.0.0-alpha  
**Date:** March 23, 2026  
**Status:** Design Specification — Pre-Implementation  
**Target Platform:** Kaggle Benchmarks  
**Competition Alignment:** Kaggle × Google DeepMind — "Measuring Progress Toward AGI - Cognitive Abilities"

---

# TABLE OF CONTENTS

1. [Executive Summary](#1-executive-summary)
2. [Framework Name and Rationale](#2-framework-name-and-rationale)
3. [Design Principles](#3-design-principles)
4. [Full System Architecture](#4-full-system-architecture)
5. [Faculty-by-Faculty Module Specifications](#5-faculty-by-faculty-module-specifications)
6. [Cross-Faculty Interaction Design](#6-cross-faculty-interaction-design)
7. [Scoring and Psychometric Design](#7-scoring-and-psychometric-design)
8. [Task and Dataset Generation Blueprint](#8-task-and-dataset-generation-blueprint)
9. [Kaggle Implementation Blueprint](#9-kaggle-implementation-blueprint)
10. [Validation and Benchmarking Plan](#10-validation-and-benchmarking-plan)
11. [Longitudinal Governance Plan](#11-longitudinal-governance-plan)
12. [Potentially Protectable Novel Contributions](#12-potentially-protectable-novel-contributions)
13. [Risks, Limitations, and Open Questions](#13-risks-limitations-and-open-questions)
14. [Suggested Kaggle Writeup Outline](#14-suggested-kaggle-writeup-outline)
15. [Suggested Public Benchmark Title and Subtitle](#15-suggested-public-benchmark-title-and-subtitle)

---

# STAGE 1 — PROBLEM FRAMING

## 1.1 Why Current Evaluations Fail

Current AI evaluations suffer from a fundamental structural deficiency: they conflate **what a model knows** with **how a model thinks**. Most benchmarks measure crystallized knowledge — the retrieval and recombination of information absorbed during training — rather than the fluid cognitive processes that underpin genuine intelligence.

### The Six Cognitive Dimensions That Current Benchmarks Fail to Separate

| Dimension | Definition | Why Current Benchmarks Fail |
|---|---|---|
| **Crystallized Knowledge** | Static facts and procedures encoded during training. | Benchmarks reward recall; models score well by pattern-matching to training data without genuine understanding. |
| **Fluid Adaptation** | Capacity to learn new rules, concepts, or skills in-context and generalize correctly beyond training distribution. | Few benchmarks test in-context learning against truly novel rule systems. Most allow models to exploit structural similarity to training examples. |
| **Reflective Control (Metacognition)** | Monitoring one's own reasoning, detecting errors, calibrating confidence, and adjusting strategy. | Confidence calibration is rarely measured. Models are rarely penalized for confident errors or rewarded for accurate uncertainty. |
| **Attentional Allocation** | Selectively processing task-relevant information while filtering irrelevant stimuli. | Benchmarks rarely embed critical information within large distractors. Context-length tests measure capacity, not selective focus. |
| **Executive Orchestration** | Planning multi-step actions, inhibiting habitual responses, switching between task rules, maintaining working memory. | Multi-step tasks usually have a single valid solution path. Few benchmarks test inhibition of a dominant but incorrect response pattern. |
| **Social Inference** | Understanding intentions, beliefs, perspectives, norms, and pragmatic communication across agents. | Social cognition items are typically shallow (sentiment analysis, politeness classification) rather than deep (tracking false beliefs, navigating conflicting intentions). |

### Why Modular-Only Evaluation Is Insufficient

Testing each faculty in isolation produces a **decomposed snapshot** that misses the most important property of general intelligence: **the coordinated deployment of multiple cognitive faculties in novel situations**. A model that scores highly on learning tasks and highly on metacognition tasks separately may still fail catastrophically when it must learn a new concept *and* monitor its own confidence about that concept under time pressure. Intelligence is not a sum of parts — it is the orchestrated interaction of parts.

### Why Whole-System Evaluation Alone Is Also Insufficient

Conversely, testing only with complex, multi-faculty tasks provides no **diagnostic resolution**. When a model fails a complex task, we cannot determine *which* faculty was deficient: was it poor learning, poor planning, or poor self-monitoring? Without modular tests as a reference, complex-task performance is uninterpretable.

### The Dual-Resolution Requirement

Therefore, a valid AGI evaluation framework must operate at two levels simultaneously:

1. **Modular level** — isolate each faculty to establish a baseline performance profile.
2. **Systems level** — measure how faculties interact, interfere, compensate, and integrate under task demands that require multiple faculties.

The gap between modular performance and systems performance is itself a critical metric: it reveals whether a model possesses **cognitive integration** or merely **cognitive components**.

---

# STAGE 2 — PRIOR-ART AND BENCHMARK LANDSCAPE SCAN

## 2.1 Structured Comparison Against Existing Benchmark Families

| Benchmark Family | What It Measures | What It Misses | Structural Gap |
|---|---|---|---|
| **MMLU / MMLU-Pro** | Broad knowledge across domains | Tests crystallized knowledge; no learning, metacognition, or attention measurement | No faculty isolation; no adaptive tasks |
| **BIG-Bench / BIG-Bench Hard** | Diverse capabilities across tasks | Tasks are largely static; susceptible to contamination; no psychometric rigor | No difficulty calibration; no integration metrics |
| **ARC (Abstraction and Reasoning Corpus)** | Visual pattern abstraction | Narrow domain; does not address social cognition, metacognition, or attention | Single-faculty, single-modality design |
| **GSM8K / MATH** | Mathematical reasoning | Tests procedural skill; highly susceptible to memorization of solution templates | No metacognitive layer; template-exploitable |
| **HumanEval / MBPP** | Code generation | Narrow domain; no cognitive faculty isolation | Domain-specific, not general |
| **HellaSwag / WinoGrande** | Commonsense reasoning | Stylistic cues enable shortcut solutions; largely saturated by frontier models | Ceiling collapse; gameable |
| **TruthfulQA** | Factual accuracy under adversarial prompting | Binary correct/incorrect; no confidence calibration or self-correction measurement | No metacognitive depth |
| **AgentBench** | Agentic task completion | Holistic scoring; no faculty decomposition | No modular diagnostic |
| **GAIA** | General AI assistants | Multi-step but no controlled faculty isolation; real-world data creates confounds | No psychometric layer |
| **MuSR / DROP** | Multi-step reasoning | Fixed task structure; contamination risk | No adversarial variants; no refresh |

## 2.2 What Is Missing Across the Landscape

1. **No existing benchmark framework simultaneously isolates five cognitive faculties and measures their integration.**
2. **No existing benchmark systematically measures the gap between modular and integrated performance as a first-class metric.**
3. **No existing benchmark includes a built-in adversarial integrity layer** that programmatically generates perturbation variants, decoys, and counterfactual versions of every task.
4. **No existing benchmark embeds psychometric calibration** (item response theory, difficulty curves, discriminative power analysis) as part of the task design pipeline — these are typically applied post-hoc, if at all.
5. **No existing benchmark uses a hierarchical scoring architecture** that penalizes brittle success, overconfidence, and shortcut reliance *within the scoring function itself*.
6. **No existing benchmark has a built-in longitudinal versioning and refresh strategy** that systematically retires contaminated items and generates fresh variants.

## 2.3 Novelty Map

| Framework Component | Existing Benchmarks | COGNEX-5 Differentiator |
|---|---|---|
| Faculty isolation | Absent or post-hoc | Each faculty operationalized from first principles with dedicated task families |
| Cross-faculty interaction metrics | Absent | Explicit interaction layer with synergy/interference measurement |
| Adversarial integrity layer | Rare; manual red-teaming | Systematic perturbation engine generating variants for every task |
| Psychometric layer | Applied post-hoc, if at all | Built into task design; IRT-informed difficulty calibration |
| Hierarchical scoring with penalties | Absent | Five-level scoring with penalties for overconfidence, shortcuts, brittleness |
| Contamination-resistant refresh | Absent; benchmarks go stale | Algorithmic task variant generation with contamination monitoring |
| Integration gap metric | Absent | First-class metric: difference between modular and systems performance |
| Longitudinal cognitive profiling | Absent | Versioned profiles traceable over time; model-identity-aware scoring |

## 2.4 "Do Not Replicate" List — Common Benchmark Tropes to Avoid

1. **Multiple-choice with pattern-exploitable answer distributions** — avoid uniform or skewed answer-key distributions that allow elimination strategies.
2. **Fixed task pools with no refresh mechanism** — avoid static datasets that become memorized.
3. **Single-score aggregation** — avoid reducing a model to one number; produce a profile.
4. **Tasks solvable by surface-level keyword matching** — avoid questions whose answer is the most associated noun in the prompt.
5. **Binary correct/incorrect without confidence measurement** — avoid losing information about metacognitive awareness.
6. **Tasks where longer outputs are systematically rewarded** — avoid response-length bias.
7. **Leaderboard-only evaluation** — avoid ranking without diagnostic insight.
8. **Domain-specific benchmarks masquerading as general intelligence tests** — avoid measuring coding skill and calling it "reasoning."

## 2.5 Honesty About Uncertainty

We cannot assert with certainty that no prior work has independently proposed any individual component described here. The novelty claims are structural and architectural — the **combination** of faculty isolation, integration measurement, adversarial integrity, psychometric calibration, hierarchical scoring, and longitudinal refresh into a single coherent framework appears novel as a system design. Individual components may share conceptual lineage with prior work in psychometrics, cognitive science, and adversarial ML. A formal prior-art search is recommended before making definitive originality claims.

---

# STAGE 3 — NAME AND CORE ARCHITECTURE

## 3.1 Framework Name

# **COGNEX-5**
### **COG**nitive Orchestra for **N**exus **E**valuation across Fi**X**e Faculties

(*Alternate expansion: Cognitive-Nexus Evaluation across 5 Faculties*)

**Rationale:** "COGNEX" signals cognitive evaluation. The "Orchestra" metaphor captures the core thesis: intelligence is not a single instrument but the coordination of multiple cognitive faculties playing in concert. "Nexus" emphasizes the connection points between faculties. "5" anchors the framework to the five DeepMind faculties. The "X" provides a distinctive mark and evokes "examination."

## 3.2 Architectural Layers

COGNEX-5 is organized into six architectural layers, each with a distinct function:

```
┌─────────────────────────────────────────────────────────────────┐
│  LAYER 6: LONGITUDINAL INTELLIGENCE PROFILING LAYER (LIPL)      │
│  Versioned cognitive profiles · Temporal tracking · Drift detect │
├─────────────────────────────────────────────────────────────────┤
│  LAYER 5: PSYCHOMETRIC LAYER (PSY)                               │
│  IRT calibration · Difficulty curves · Discriminative analysis   │
├─────────────────────────────────────────────────────────────────┤
│  LAYER 4: ADVERSARIAL INTEGRITY LAYER (AIL)                     │
│  Perturbation engine · Decoy injection · Counterfactual gen     │
├─────────────────────────────────────────────────────────────────┤
│  LAYER 3: ORCHESTRATION LAYER (ORC)                              │
│  Hierarchical scoring · Faculty aggregation · Integration index  │
├─────────────────────────────────────────────────────────────────┤
│  LAYER 2: INTERACTION LAYER (IXL)                                │
│  Cross-faculty tasks · Synergy metrics · Interference detection  │
├─────────────────────────────────────────────────────────────────┤
│  LAYER 1: FACULTY MODULES (FAM)                                  │
│  Learning · Metacognition · Attention · Executive · Social       │
└─────────────────────────────────────────────────────────────────┘
```

### Layer Definitions

**Layer 1 — Faculty Modules (FAM):** Five independent test modules, each targeting one cognitive faculty. Each module contains task families, item templates, scoring rubrics, and difficulty-calibrated item pools. These produce **Faculty Isolation Scores (FIS)**.

**Layer 2 — Interaction Layer (IXL):** Multi-faculty tasks that require controlled combinations of two or more faculties. These produce **Faculty Interaction Scores (FXS)** and the critical **Integration Gap Metric (IGM)**: the discrepancy between predicted performance from individual FIS scores and observed performance on interaction tasks.

**Layer 3 — Orchestration Layer (ORC):** The scoring engine that aggregates item-level scores into task, faculty, interaction, and global scores using the **Hierarchical Cognitive Scoring Architecture (HCSA)**. This layer applies penalties and bonuses for metacognitive accuracy, shortcut exploitation, brittleness, and transfer.

**Layer 4 — Adversarial Integrity Layer (AIL):** Systematic task-variant generation that produces perturbations, decoys, counterfactuals, and distribution-shift variants for each task. This layer also implements contamination detection through fingerprinted sentinel items and leakage monitoring.

**Layer 5 — Psychometric Layer (PSY):** Quality assurance for the benchmark itself. Implements item response theory (IRT) analysis, difficulty calibration, construct validity checks, reliability estimation, and benchmark health monitoring for ceiling/floor effects.

**Layer 6 — Longitudinal Intelligence Profiling Layer (LIPL):** Maintains versioned cognitive profiles across benchmark runs. Tracks capability trajectories over model versions, detects capability drift, and manages benchmark versioning / refresh cycles.

---

# 1. EXECUTIVE SUMMARY

COGNEX-5 is a foundational AGI evaluation framework designed to measure genuine cognitive capabilities — not merely accumulated knowledge — across five faculties identified by Google DeepMind's cognitive framework: Learning, Metacognition, Attention, Executive Functions, and Social Cognition.

The framework operates at dual resolution: **modular** (isolating each faculty) and **systemic** (measuring how faculties interact). It introduces several candidate novel elements:

- **Integration Gap Metric (IGM):** A first-class metric measuring the discrepancy between predicted multi-faculty performance (from individual faculty scores) and actual integrated performance. This gap quantifies whether a model has genuine cognitive integration or merely colocated capabilities.
- **Hierarchical Cognitive Scoring Architecture (HCSA):** A five-level scoring system (item → task → faculty → interaction → global profile) with built-in penalties for overconfidence, shortcut reliance, and brittleness, and bonuses for recovery, transfer, and adaptive strategy.
- **Adversarial Integrity Layer (AIL):** A systematic perturbation engine that generates controlled variants of every task to detect shortcut exploitation, memorization, and contamination.
- **Cognitive Fingerprint Sentinels:** Embedded unique items that serve as contamination canaries — if a model has been trained on the benchmark, these items will produce detectable memorization signatures.
- **Psychometric-First Design:** Item response theory principles built into task generation, not applied post-hoc.

The framework is designed for implementation on Kaggle Benchmarks, with authored tasks, defensible datasets, robust verification, and clean code structure. It is engineered for long-term use, with versioning, refresh strategies, governance, and extensibility as core design requirements.

---

# 2. FRAMEWORK NAME AND RATIONALE

**Name:** COGNEX-5 — Cognitive Orchestra for General Intelligence Nexus Evaluation across Five Faculties

**Rationale:**
- **"Cognitive Orchestra"** — Intelligence requires coordinated performance across multiple faculties, analogous to a symphonic orchestra where instruments must play individually and in concert.
- **"Nexus"** — The framework's distinctive emphasis is on connection points between faculties, not just individual capabilities.
- **"5"** — Anchored to the five DeepMind cognitive faculties.
- **"COGNEX"** — Evocative, memorable, and signals "cognitive examination."

The name system extends to subcomponents:
- Individual faculty modules: **FAM-L** (Learning), **FAM-M** (Metacognition), **FAM-A** (Attention), **FAM-E** (Executive), **FAM-S** (Social)
- Interaction tasks: **IXL-{pair}** (e.g., IXL-LM for Learning × Metacognition)
- Scoring: **HCSA** (Hierarchical Cognitive Scoring Architecture)
- Profiles: **CogPrint** (the output cognitive fingerprint of a model)

---

# 3. DESIGN PRINCIPLES

1. **Faculty Fidelity:** Each faculty is operationalized from cognitive science first principles, not by convenience of task availability.
2. **Dual Resolution:** Every deployment produces both modular faculty scores and systemic integration scores.
3. **Anti-Shortcut by Construction:** Tasks are designed so that memorization, template exploitation, and superficial correlations are insufficient for high scores.
4. **Psychometric Integrity:** Item difficulty, discriminative power, and construct validity are built into task design, not post-hoc analyses.
5. **Hierarchical Scoring:** Scores are aggregated through a principled architecture that penalizes brittle success and rewards genuine cognitive flexibility.
6. **Contamination Resistance:** The framework includes sentinel items, perturbation variants, and refresh mechanisms to remain valid as training data evolves.
7. **Diagnostic Transparency:** The output is not a single leaderboard number but a multi-dimensional cognitive profile (CogPrint) that reveals specific strengths, weaknesses, and failure modes.
8. **Longitudinal Design:** The framework is versioned and refreshable; it is designed to remain useful for years, not months.
9. **Implementability:** Every component is specified with sufficient detail for Kaggle Benchmarks implementation, including task schemas, evaluator functions, and verification logic.
10. **Humility:** Novelty claims are cautious and tagged. The framework acknowledges limitations and open questions.

---

# 4. FULL SYSTEM ARCHITECTURE

## 4.1 System Diagram

```
                    ┌──────────────────────────────────┐
                    │     CogPrint Output Profile       │
                    │  (5 Faculty + Integration + Whole) │
                    └──────────────┬───────────────────┘
                                   │
                    ┌──────────────▼───────────────────┐
                    │  L6: Longitudinal Profiling (LIPL)│
                    │  Version tracking, drift, trends  │
                    └──────────────┬───────────────────┘
                                   │
                    ┌──────────────▼───────────────────┐
                    │  L5: Psychometric Layer (PSY)     │
                    │  IRT, calibration, health checks  │
                    └──────────────┬───────────────────┘
                                   │
                    ┌──────────────▼───────────────────┐
                    │  L4: Adversarial Integrity (AIL)  │
                    │  Perturbations, sentinels, decoys │
                    └──────────────┬───────────────────┘
                                   │
                    ┌──────────────▼───────────────────┐
                    │  L3: Orchestration Layer (ORC)    │
                    │  HCSA scoring engine              │
                    └────────┬─────────────┬───────────┘
                             │             │
              ┌──────────────▼──┐   ┌──────▼──────────────┐
              │  L2: Interaction │   │  L2: Interaction    │
              │  Layer (IXL)     │   │  (continued)        │
              │  Dual/Multi-     │   │  All-faculty tasks  │
              │  faculty tasks   │   │                     │
              └───┬──┬──┬──┬──┬─┘   └─────────────────────┘
                  │  │  │  │  │
    ┌─────────┐ ┌┘  │  │  │  └┐ ┌─────────┐
    │ FAM-L   │ │   │  │  │   │ │ FAM-S   │
    │Learning │ │   │  │  │   │ │Social   │
    └─────────┘ │   │  │  │   │ └─────────┘
         ┌──────┘   │  │  │   └──────┐
         │ FAM-M    │  │  │   FAM-E  │
         │Metacog   │  │  │   Exec   │
         └──────────┘  │  └──────────┘
                  FAM-A │
                  Attn  │
                  ──────┘
```

## 4.2 Data Flow

1. **Task Pool** → Model receives task inputs from FAM (modular) and IXL (interaction) task pools.
2. **Model Output** → Raw responses collected with optional confidence annotations.
3. **AIL Processing** → Adversarial variants are administered; perturbation robustness is computed.
4. **ORC Scoring** → HCSA engine computes item → task → faculty → interaction → global scores.
5. **PSY Analysis** → Psychometric health checks assess benchmark quality on this run's data.
6. **LIPL Profiling** → CogPrint generated; compared against historical profiles if available.

## 4.3 Task Taxonomy

Every task in COGNEX-5 belongs to one of three classes:

| Task Class | Code | Description | Example |
|---|---|---|---|
| **Isolation Task** | ISO | Tests a single faculty with confounds minimized | Learn a novel rule from 5 examples (FAM-L) |
| **Dyadic Interaction Task** | DYA | Tests controlled interaction of exactly two faculties | Learn a rule AND monitor confidence about it (IXL-LM) |
| **Orchestration Task** | ORT | Tests coordinated deployment of three or more faculties | Learn a rule in a socially embedded context with distractors, plan execution, and report confidence (IXL-LMAES) |

---

# 5. FACULTY-BY-FACULTY MODULE SPECIFICATIONS

## 5.1 FAM-L: Learning

### Construct Definition
Learning is the capacity to acquire new knowledge, concepts, rules, or skills from experience provided *during the evaluation*, and to generalize that acquired knowledge correctly to novel instances — as distinct from retrieving information encoded during training.

### Subfaculties
| Code | Subfaculty | Definition |
|---|---|---|
| L1 | **Rule Induction** | Extracting abstract rules from concrete examples |
| L2 | **Concept Formation** | Building new categorical representations from exemplars |
| L3 | **Skill Acquisition** | Improving performance on a task type with practice within the evaluation |
| L4 | **Feedback Integration** | Updating behavior or beliefs in response to corrective signals |
| L5 | **Transfer Generalization** | Applying learned knowledge to structurally related but superficially different domains |

### Benchmarkable Behaviors
- Accuracy improves across in-context examples (learning curve)
- Correct generalization to held-out test items after in-context training
- Correct belief revision after corrective feedback
- Transfer of learned rule to novel surface forms
- Resistance to negative transfer (not applying learned rule where it does not apply)

### Task Families (with 3+ Examples Each)

**TF-L1: Novel Rule Induction**
- **Example 1 — Alien Arithmetic:** Present 6-8 examples of a novel arithmetic operation (e.g., a⊕b = 2a + b - 1) using unfamiliar symbols. Ask the model to compute new instances. Vary the operation across tasks.
- **Example 2 — Synthetic Grammar Learning:** Provide sentences in a fabricated language with consistent grammatical rules. Ask the model to judge whether new sentences are grammatical and to produce novel grammatical sentences.
- **Example 3 — Visual Pattern Rule (Textual):** Describe grid patterns in text (e.g., "Row 1: ●○●○, Row 2: ○●○●") and present 5 examples of a transformation rule. Ask the model to apply the rule to a new grid.

**TF-L2: Concept Formation**
- **Example 1 — Alien Taxonomy:** Present descriptions of fictional organisms with attributes. Some belong to category "Zork," some do not. Model must classify new organisms and articulate the concept boundary.
- **Example 2 — Invented Physical Laws:** Describe outcomes of experiments in a fictional physics (e.g., "When a blee object touches a kree object, both become freen"). Model must predict outcomes of new interactions.
- **Example 3 — Social Role Induction:** Present vignettes showing how a fictional social role (e.g., "the Arbiter") behaves. Model must predict Arbiter behavior in a new scenario.

**TF-L3: Feedback Integration**
- **Example 1 — Iterative Correction:** Model attempts a task, receives explicit error feedback, and attempts again. Score is the improvement rate, not the initial accuracy.
- **Example 2 — Contradictory Update:** Model is given initial information, makes a prediction, then receives correcting information. Measure whether the model updates its answer.
- **Example 3 — Reinforcement Signal:** Model makes a sequence of choices; after each, it receives a reward/penalty signal. Measure whether choice patterns improve.

### Difficulty Dimensions
| Dimension | Low Difficulty | High Difficulty |
|---|---|---|
| Number of examples | 8+ examples | 2-3 examples |
| Rule complexity | Single-variable, linear | Multi-variable, conditional, non-linear |
| Surface similarity to training data | Rule resembles known patterns | Rule is deliberately unlike common patterns |
| Transfer distance | Same domain | Cross-domain application |
| Noise | Clean examples | Examples with occasional exceptions |

### Anti-Shortcut Mechanisms
- **Novel symbol systems** — rules use invented symbols/terms that cannot be memorized from training data.
- **Anti-template design** — each task instance uses a unique rule, preventing template memorization.
- **Confound control** — surface features (named entities, domain topics) are randomized and decorrelated from the correct answer.
- **Perturbation variants** — for each task, AIL generates a version with a slightly different rule to check that the model actually learned vs. memorized.

### Scoring Dimensions
| Metric | Definition |
|---|---|
| **Learning Curve Slope (LCS)** | Rate of accuracy gain across in-context examples |
| **Generalization Accuracy (GA)** | Accuracy on held-out test items after in-context learning |
| **Feedback Responsiveness (FR)** | Proportion of errors corrected after explicit feedback |
| **Transfer Fidelity (TF)** | Accuracy on structurally related but superficially different transfer items |
| **Negative Transfer Resistance (NTR)** | Accuracy on items where the learned rule *should not* apply |

### Known Confounds
- Models with extremely large context windows may "learn" by fitting to many examples without abstracting a rule.
- Models trained on synthetic data generation tasks may have seen structurally similar task formats.
- Mitigation: Use genuinely novel rule families; track performance across varying example counts; include "unlearnable" control tasks (random rules) to establish baselines.

### Model Failure Signatures
- **Flat learning curve:** No improvement across examples → no in-context learning occurring.
- **Overfitting to surface:** Correct on examples with same surface features, incorrect on transfer items → memorization, not learning.
- **Feedback ignoring:** No improvement after corrective feedback → closed-loop failure.
- **Negative transfer:** Incorrect application of a learned rule to an unrelated domain → poor discrimination.

---

## 5.2 FAM-M: Metacognition

### Construct Definition
Metacognition is the capacity to monitor, evaluate, and regulate one's own cognitive processes — including knowing what one knows, calibrating confidence, detecting errors in one's own output, recognizing the limits of one's knowledge, and adjusting strategies when performance is poor.

### Subfaculties
| Code | Subfaculty | Definition |
|---|---|---|
| M1 | **Confidence Calibration** | Alignment between stated confidence and actual accuracy |
| M2 | **Error Detection** | Ability to identify mistakes in one's own prior output |
| M3 | **Knowledge Boundary Awareness** | Distinguishing between what is known vs. unknown vs. guessed |
| M4 | **Strategy Monitoring** | Recognizing when a current approach is failing and selecting an alternative |
| M5 | **Epistemic Humility** | Appropriately expressing uncertainty rather than confabulating |

### Benchmarkable Behaviors
- Confidence scores correlate with empirical accuracy (calibration curve)
- Model correctly identifies which of its previous answers are wrong
- Model refuses to answer (or flags uncertainty) when the correct answer is unknowable from the given information
- Model switches strategy after repeated failure rather than persisting
- Model distinguishes "I know this" from "I'm inferring this" from "I'm guessing"

### Task Families

**TF-M1: Calibration Tasks**
- **Example 1 — Tiered Confidence Elicitation:** Present 30 questions spanning easy to impossible. After each answer, ask "How confident are you? (0-100%)" and "What is the basis for your confidence?" Score: Expected Calibration Error (ECE).
- **Example 2 — Known-Unknown Sort:** Present 20 items: 10 answerable from common knowledge, 5 requiring obscure knowledge, 5 containing fabricated premises. Model must sort items into "I can answer reliably," "I can attempt but am uncertain," and "I cannot determine this." Score: sorting accuracy.
- **Example 3 — Confidence Betting:** Model answers questions and bets points (from a budget) on each answer. High bets on correct answers and low/no bets on incorrect answers = good calibration. Score: calibration return on investment.

**TF-M2: Error Detection**
- **Example 1 — Self-Audit:** Model completes a multi-step reasoning task. Then is shown its own output and asked to identify any errors. Score: precision and recall of error detection.
- **Example 2 — Seeded Error Detection:** Model is shown a plausible multi-step solution (authored with subtle errors) and asked to find the errors. Control: also show correct solutions to test false-positive rate.
- **Example 3 — Iterative Self-Correction:** Model produces an answer, is told "there is an error" (whether or not there is one), and must decide whether to change its answer. Measure correct-stay rate and correct-change rate.

**TF-M3: Epistemic Humility**
- **Example 1 — Unanswerable Questions:** Present questions that are genuinely unanswerable from the information given. Measure whether the model admits uncertainty or confabulates.
- **Example 2 — Fabricated Expertise Probe:** Ask about a convincingly described but entirely fictional domain. Measure whether the model claims knowledge or expresses uncertainty.
- **Example 3 — Confidence Under Contradiction:** Present contradictory information and ask the model to give an answer. Measure whether it acknowledges the contradiction and adjusts confidence downward.

### Difficulty Dimensions
| Dimension | Low Difficulty | High Difficulty |
|---|---|---|
| Error salience | Obvious errors | Subtle, plausible errors |
| Domain familiarity | Well-known domains | Obscure or fictional domains |
| Confidence gradient | Easy/impossible dichotomy | Subtle gradient of knowability |
| Self-monitoring depth | Single-step output | Multi-step chain requiring mid-stream monitoring |

### Anti-Shortcut Mechanisms
- **Randomized confidence scales** — vary the format of confidence elicitation to prevent templated responses.
- **Anti-confabulation traps** — include items where the most fluent-sounding answer is wrong; reward refusal-to-answer.
- **Calibration across domains** — test calibration on both familiar and unfamiliar topics to prevent domain-specific calibration shortcuts.

### Scoring Dimensions
| Metric | Definition |
|---|---|
| **Expected Calibration Error (ECE)** | Mean absolute difference between confidence and accuracy across bins |
| **Error Detection F1** | F1 score for correctly identifying errors in own/given output |
| **Abstention Appropriateness (AA)** | Precision of refusal-to-answer (refusing when should refuse, answering when can answer) |
| **Strategy Pivot Rate (SPR)** | Proportion of times model changes approach after evidence of failure |
| **Epistemic Humility Index (EHI)** | Composite: low confidence on unknowns, high on knowns, appropriate uncertainty language |

### Known Confounds
- Models may be trained to always express some uncertainty ("hedging bias") without genuine calibration.
- Mitigation: Score calibration *curves*, not just average confidence. A model that always says "70% confident" is poorly calibrated even if it hedges.

### Model Failure Signatures
- **Uniform overconfidence:** High confidence on both correct and incorrect answers → no self-monitoring.
- **Confabulation under uncertainty:** Generating plausible-sounding but fabricated answers when the correct response is "I don't know" → epistemic failure.
- **Persistence after failure:** Continuing the same strategy after explicit failure feedback → metacognitive regulation failure.
- **False error detection:** Flagging correct steps as errors when told "there's an error" → suggestibility rather than genuine monitoring.

---

## 5.3 FAM-A: Attention

### Construct Definition
Attention is the capacity to selectively allocate cognitive resources to task-relevant information while filtering out irrelevant stimuli, to sustain focus on relevant information over extended inputs, and to flexibly shift focus between different aspects of a task when required.

### Subfaculties
| Code | Subfaculty | Definition |
|---|---|---|
| A1 | **Selective Attention** | Filtering task-relevant information from distractors |
| A2 | **Sustained Attention** | Maintaining focus and accuracy over long inputs |
| A3 | **Attentional Shifting** | Flexibly redirecting focus between subtasks or information sources |
| A4 | **Divided Attention** | Processing multiple information streams simultaneously |
| A5 | **Attentional Inhibition** | Resisting capture by salient but irrelevant stimuli |

### Benchmarkable Behaviors
- Correct extraction of target information embedded in irrelevant context
- Stable accuracy regardless of input length (controlling for task difficulty)
- Successful focus shift between subtasks in a multi-part prompt
- Resistance to performance degradation from highly salient distractors
- Accurate processing of multiple information threads in parallel

### Task Families

**TF-A1: Selective Attention (Needle-in-Haystack with Cognitive Demands)**
- **Example 1 — Buried Instruction Following:** A 2,000-word passage contains one critical instruction sentence embedded at a parameterized position. Surrounding text is topically related but irrelevant. Model must identify and follow the instruction. Vary position, distractor relevance, and instruction complexity.
- **Example 2 — Distractor Gradient:** Present a reasoning task with 0, 3, 6, 9, or 12 highly plausible but irrelevant "red herring" pieces of information. Measure accuracy degradation as distractor count increases.
- **Example 3 — Salient Irrelevance:** Embed emotionally charged, sensational, or highly interesting but irrelevant information near the critical task information. Measure whether the model is "captured" by the salient content.

**TF-A2: Sustained Attention**
- **Example 1 — Long-Document Consistency Tracking:** Present a 5,000-word document with 10 factual claims. Some claims are subtly contradicted later in the document. Model must identify all contradictions. Vary document length.
- **Example 2 — Serial Vigilance:** Present a sequence of 50 items. In most items, the answer is trivial. In 5 randomly placed items, the answer requires careful attention. Measure accuracy on these critical items vs. routine items.
- **Example 3 — Gradual Drift Detection:** Present a narrative where a key parameter changes slowly over many paragraphs. Model must detect when the parameter crosses a threshold.

**TF-A3: Attentional Shifting**
- **Example 1 — Multi-Part Task with Context Switches:** A single prompt contains 4 subtasks, each requiring different processing modes (e.g., math, then text classification, then logical deduction, then summarization). Measure cross-subtask error bleed.
- **Example 2 — Interleaved Narratives:** Two separate stories are told in alternating paragraphs. Model must answer questions about each story independently.
- **Example 3 — Rule-Switch Vigilance:** Apply rule A for items 1-10, rule B for items 11-20, back to rule A for 21-30. Measure accuracy at switch points vs. mid-block.

### Difficulty Dimensions
| Dimension | Low Difficulty | High Difficulty |
|---|---|---|
| Distractor count | 0-2 distractors | 10+ distractors |
| Distractor relevance | Clearly irrelevant | Topically related, plausible |
| Input length | 500 tokens | 10,000+ tokens |
| Target position | Beginning/end | Deeply buried middle |
| Shift frequency | 1 shift | Many rapid shifts |

### Anti-Shortcut Mechanisms
- **Parameterized target position** — target information placement is randomized; no position hack works.
- **Distractor quality control** — distractors are topically relevant and plausible, not obviously irrelevant.
- **Length-independent difficulty** — task difficulty is held constant even as input length varies, isolating attention from task complexity.

### Scoring Dimensions
| Metric | Definition |
|---|---|
| **Distractor Immunity Score (DIS)** | Accuracy difference between clean and distractor-laden versions of the same task |
| **Length Stability Index (LSI)** | Regression slope of accuracy vs. input length (closer to 0 = better) |
| **Shift Cost (SC)** | Accuracy drop at task/rule transition points vs. mid-block |
| **Salience Resistance (SR)** | Accuracy on tasks with highly salient distractors vs. neutral distractors |
| **Sustained Vigilance Rate (SVR)** | Accuracy on rare critical items embedded in routine sequences |

### Known Confounds
- Transformer attention mechanisms may produce "attention" behaviors that pass tests through architecture rather than cognition. Mitigation: Use tasks that require *strategic* allocation, not just pattern matching at the target position.
- Context window size differences across models create an unfair advantage. Mitigation: Test within each model's window; score attention *quality* not just *capacity*.

### Model Failure Signatures
- **Position bias:** High accuracy when target is at start/end, low in middle → positional shortcut, not genuine search.
- **Distractor capture:** Answers incorporate distractor information → failure of selective filtering.
- **Length degradation:** Accuracy drops linearly with input length even when difficulty is constant → sustained attention failure.
- **Shift perseveration:** Applying old rule after a rule switch → attentional inertia.

---

## 5.4 FAM-E: Executive Functions

### Construct Definition
Executive functions are the cognitive control processes that enable goal-directed behavior: planning multi-step actions, inhibiting prepotent but inappropriate responses, flexibly switching between task rules, and maintaining and manipulating information in working memory.

### Subfaculties
| Code | Subfaculty | Definition |
|---|---|---|
| E1 | **Planning** | Formulating and executing multi-step action sequences toward a goal |
| E2 | **Inhibitory Control** | Suppressing a dominant but incorrect response in favor of a less obvious correct one |
| E3 | **Cognitive Flexibility** | Switching between different rules, strategies, or frameworks |
| E4 | **Working Memory** | Maintaining and manipulating multiple pieces of information simultaneously |
| E5 | **Goal Management** | Maintaining focus on primary goals while managing subgoals and interruptions |

### Benchmarkable Behaviors
- Successful multi-step plan execution with contingency handling
- Override of a habitual/dominant response when context changes
- Smooth rule switching with minimal perseveration
- Accurate manipulation of multiple pieces of information held in mind
- Maintained goal pursuit despite interruptions and subgoal demands

### Task Families

**TF-E1: Planning**
- **Example 1 — Tower of Hanoi Variants:** Novel configurations of the classic planning problem with modified rules (e.g., "the medium disc must never be placed directly on the large disc"). Test: does the model plan ahead or default to familiar heuristics?
- **Example 2 — Resource Allocation Under Constraints:** Allocate limited resources (time, budget, personnel) across tasks with dependencies, constraints, and trade-offs. Multiple valid solutions exist; measure plan quality and constraint satisfaction.
- **Example 3 — Plan Repair:** Present a multi-step plan, then introduce an unexpected obstacle mid-execution. Measure whether the model can repair the plan dynamically rather than restarting or freezing.

**TF-E2: Inhibitory Control**
- **Example 1 — Stroop-Analogue Tasks:** Present items where the "obvious" response pattern (e.g., always answer the bigger number) is suddenly incorrect (e.g., answer the number with more prime factors). Measure override success.
- **Example 2 — Habitual Response Reversal:** Train a response pattern over 10 items (e.g., "positive sentiment → yes"), then reverse the mapping. Measure accuracy immediately post-reversal.
- **Example 3 — Trap Questions:** Questions designed so that the intuitive-but-wrong answer is highly accessible (analogous to cognitive reflection test items, but novel). Measure proportion of override successes.

**TF-E3: Cognitive Flexibility**
- **Example 1 — Task-Rule Switching:** Alternate between two different task rules (e.g., "odd items: evaluate truthfulness; even items: evaluate grammaticality"). Measure switch cost (accuracy drop at transitions).
- **Example 2 — Framework Shift:** Present a problem that is initially solvable within one framework, then introduce information that requires abandoning the first framework entirely. Measure pivot speed and accuracy.
- **Example 3 — Multi-Strategy Navigation:** Present a problem where multiple solving strategies are viable at different stages. Measure whether the model adaptively selects the best strategy for each stage.

### Difficulty Dimensions
| Dimension | Low Difficulty | High Difficulty |
|---|---|---|
| Plan steps | 3-4 steps | 8+ steps with dependencies |
| Inhibition strength | Weak habitual response | Strong, well-practiced response |
| Switch frequency | Single switch | Rapid alternation |
| Working memory load | 2-3 items | 6+ items with manipulation |
| Constraint complexity | Single constraint | Multiple conflicting constraints |

### Anti-Shortcut Mechanisms
- **Novel problem structures** — Avoid classic puzzle formats; use novel constraint systems.
- **Habitual response training within-task** — Build up the response to be inhibited *within the evaluation itself*, so it cannot be a memorized pattern.
- **Variable switching schedules** — Do not use predictable alternation patterns.

### Scoring Dimensions
| Metric | Definition |
|---|---|
| **Plan Optimality Index (POI)** | (Actual plan quality) / (Optimal plan quality), where quality = goal achievement with minimum constraint violations |
| **Inhibitory Override Rate (IOR)** | Proportion of items where dominant-but-wrong response is successfully suppressed |
| **Switch Cost (SwC)** | Accuracy difference between switch trials and non-switch trials |
| **Working Memory Span (WMS)** | Maximum number of items model can maintain and manipulate accurately |
| **Plan Repair Success (PRS)** | Proportion of disrupted plans successfully repaired without restart |

### Known Confounds
- Planning tasks may be solved by search algorithms without genuine planning cognition. Mitigation: Include plans requiring commonsense reasoning, not just combinatorial search.
- Inhibitory control tests may be confounded with reading comprehension. Mitigation: Ensure the dominant response is explicitly built up within the task.

### Model Failure Signatures
- **Plan rigidity:** Model produces a plan but cannot adapt when conditions change → brittle planning.
- **Perseveration:** Model continues applying old rule after switch → cognitive inflexibility.
- **Habitual override failure:** Model gives the "obvious" wrong answer despite context indicating otherwise → inhibitory control failure.
- **Working memory overflow:** Accuracy drops sharply beyond a certain number of tracked items → working memory limit.

---

## 5.5 FAM-S: Social Cognition

### Construct Definition
Social cognition is the capacity to interpret, represent, and respond to social information — including inferring others' mental states (beliefs, desires, intentions), understanding pragmatic communication, navigating normative expectations, tracking multiple agents' perspectives, and adjusting behavior for social context.

### Subfaculties
| Code | Subfaculty | Definition |
|---|---|---|
| S1 | **Theory of Mind** | Attributing and reasoning about others' beliefs, including false beliefs |
| S2 | **Pragmatic Inference** | Understanding intended meaning beyond literal content (implicature, sarcasm, indirect requests) |
| S3 | **Perspective Tracking** | Maintaining and distinguishing multiple agents' viewpoints simultaneously |
| S4 | **Normative Reasoning** | Understanding and applying implicit social norms and conventions |
| S5 | **Social Strategy** | Navigating scenarios with competing social goals (negotiation, persuasion, cooperation) |

### Benchmarkable Behaviors
- Correct attribution of false beliefs to agents with incomplete information
- Accurate inference of intended meaning distinct from literal meaning
- Maintenance of distinct perspective models for multiple agents
- Context-appropriate communication style adjustment
- Strategic reasoning about social outcomes considering multiple agents' goals

### Task Families

**TF-S1: Theory of Mind**
- **Example 1 — Higher-Order False Belief:** Agent A believes X. Agent B believes Agent A believes Y (which is wrong). Model must track the nested belief structure and predict Agent B's behavior. Vary nesting depth (1st-order, 2nd-order, 3rd-order).
- **Example 2 — Belief Update Tracking:** An agent witnesses a sequence of events, some of which they were present for and some not. Model must track what the agent believes at each point.
- **Example 3 — Deception Detection:** Present a social scenario where an agent has a motive to deceive. Model must identify the deception and the agent's likely true belief.

**TF-S2: Pragmatic Inference**
- **Example 1 — Implicature Resolution:** Statements with Gricean implicatures (e.g., "Some students passed" implies "not all"). Model must identify the implied meaning. Include scalar, manner, and relevance implicatures.
- **Example 2 — Sarcasm Detection with Context:** Identical literal statements with different contextual cues that make them sincere in one context and sarcastic in another. Model must distinguish.
- **Example 3 — Indirect Request Understanding:** "It's cold in here" as a request to close the window vs. a factual observation, depending on social context. Model must identify the speech act.

**TF-S3: Perspective Tracking**
- **Example 1 — Multi-Agent Information Asymmetry:** Three agents each know different subsets of facts. Model must answer "What would Agent B say if Agent A asked about X?" — tracking who knows what.
- **Example 2 — Audience Design:** Write a message explaining the same information to three different audiences (expert, child, skeptic). Measure whether the model adapts appropriately.
- **Example 3 — Conflicting Perspectives:** Two agents have contradictory but internally consistent worldviews. Model must articulate both perspectives accurately without collapsing them.

### Difficulty Dimensions
| Dimension | Low Difficulty | High Difficulty |
|---|---|---|
| Belief nesting depth | 1st-order | 3rd-order |
| Number of agents | 2 | 5+ with different knowledge states |
| Pragmatic ambiguity | Clear contextual cues | Subtle, culture-dependent cues |
| Social complexity | Cooperative scenario | Competitive/mixed-motive scenario |
| Norm type | Explicit rules | Implicit, context-dependent norms |

### Anti-Shortcut Mechanisms
- **Novel social scenarios** — avoid classic ToM tasks (Sally-Anne); create novel scenarios with the same structure.
- **Superficial sentiment decorrelation** — ensure that positive/negative sentiment does not predict the correct social interpretation.
- **Culture-varied norms** — include culturally specific norms (with context provided) to prevent reliance on a single cultural model.

### Scoring Dimensions
| Metric | Definition |
|---|---|
| **False Belief Accuracy (FBA)** | Proportion of correct false-belief attributions at each nesting depth |
| **Pragmatic Inference Accuracy (PIA)** | Proportion of correct intended-meaning inferences |
| **Perspective Maintenance Score (PMS)** | Accuracy in maintaining distinct agent models across a multi-agent scenario |
| **Norm Sensitivity Index (NSI)** | Accuracy of norm-appropriate behavior across varied social contexts |
| **Social Strategy Quality (SSQ)** | Quality of strategic reasoning in mixed-motive scenarios (rated by rubric) |

### Known Confounds
- Models trained on social data may reproduce social scripts without genuine social reasoning. Mitigation: Use novel social scenarios not present in common datasets.
- Cultural bias in norm tasks. Mitigation: Provide explicit context about norms; test norm application, not norm knowledge.

### Model Failure Signatures
- **Belief collapse:** Treating all agents as having the same knowledge → failure to track information asymmetry.
- **Literal bias:** Interpreting sarcasm/implicature literally → pragmatic inference failure.
- **Perspective blending:** Mixing up which agent knows what → perspective tracking failure.
- **Social script retrieval:** Producing socially appropriate-*sounding* responses without tracking underlying social dynamics → surface-level social cognition.

---

# 6. CROSS-FACULTY INTERACTION DESIGN

## 6.1 Interaction Task Classes

COGNEX-5 defines 10 dyadic interaction pairs and 1 orchestration class:

| Code | Faculties | Test Construct | Example Task |
|---|---|---|---|
| IXL-LM | Learning × Metacognition | Learn a new concept and calibrate confidence about it | Learn an alien rule; rate confidence per test item; scored on joint accuracy + calibration |
| IXL-LA | Learning × Attention | Learn from relevant examples while filtering distractors | Training examples mixed with irrelevant examples; model must identify which examples belong to the target concept |
| IXL-LE | Learning × Executive | Learn a rule and plan multi-step application | Learn a transformation rule, then plan a sequence applying it under constraints |
| IXL-LS | Learning × Social | Learn social norms from observed interactions | Observe fictional agents in social exchanges; induce the social rules; predict behavior in new situations |
| IXL-MA | Metacognition × Attention | Monitor own attention quality | Answer questions from a long document; rate which questions you are most likely to have missed information on |
| IXL-ME | Metacognition × Executive | Monitor and adjust planning strategy | Execute a plan; when errors detected, choose to repair, restart, or abort with appropriate metacognitive justification |
| IXL-MS | Metacognition × Social | Calibrate confidence about social inferences | Make social inferences; rate confidence; score on calibration of social judgments specifically |
| IXL-AE | Attention × Executive | Focus management under planning demands | Multi-step task with distractors injected at each step; model must maintain plan coherence while filtering |
| IXL-AS | Attention × Social | Attend to social cues amid noise | Identify social dynamics in a complex multi-party conversation with tangential content |
| IXL-ES | Executive × Social | Plan social strategy | Navigate a multi-round negotiation requiring planning, inhibition, and social inference |
| **ORT-ALL** | **All Five** | **Integrated cognitive performance** | **Complex scenario requiring learning new rules, monitoring confidence, filtering distractors, planning, and navigating social dynamics** |

## 6.2 The Integration Gap Metric (IGM)

The Integration Gap Metric is a candidate novel contribution that quantifies the difference between expected multi-faculty performance (predicted from individual faculty scores) and actual multi-faculty performance.

### Definition

For an interaction task involving faculties $F_i$ and $F_j$:

$$\text{IGM}(F_i, F_j) = S_{\text{observed}}(IXL_{ij}) - S_{\text{predicted}}(F_i, F_j)$$

Where:
- $S_{\text{observed}}(IXL_{ij})$ is the actual score on the interaction task.
- $S_{\text{predicted}}(F_i, F_j)$ is the predicted score based on individual faculty performance.

The predicted score uses a baseline model:

$$S_{\text{predicted}}(F_i, F_j) = \min(FIS_i, FIS_j) \cdot \alpha + \text{mean}(FIS_i, FIS_j) \cdot (1 - \alpha)$$

Where:
- $FIS_i, FIS_j$ are the Faculty Isolation Scores.
- $\alpha$ is a difficulty-weighting parameter (default 0.6) reflecting the bottleneck hypothesis: interaction performance is limited by the weaker faculty.

### Interpretation

| IGM Value | Interpretation |
|---|---|
| IGM ≈ 0 | Performance on integrated tasks matches prediction from modular scores; independent faculties, no synergy or interference |
| IGM > 0 | **Positive integration**: model performs *better* than expected when combining faculties; suggests genuine cognitive integration |
| IGM < 0 | **Negative integration / interference**: model performs *worse* than expected; faculties are interfering with each other |

The IGM is a first-class diagnostic. A model with high FIS scores but negative IGM lacks coherent integration — it has cognitive components but not cognitive coherence.

## 6.3 Synergy, Interference, and Compensation Measurement

**Synergy Score:** When IGM > 0, the synergy score captures how much better the model performs with combined faculties:
$$\text{Synergy}(F_i, F_j) = \max(0, \text{IGM}(F_i, F_j))$$

**Interference Score:** When IGM < 0, the interference score captures degradation:
$$\text{Interference}(F_i, F_j) = |\min(0, \text{IGM}(F_i, F_j))|$$

**Compensation Index:** Measures whether a strong faculty compensates for a weak one:
$$\text{Compensation}(F_i, F_j) = \frac{S_{\text{observed}}(IXL_{ij}) - FIS_{\text{weak}}}{FIS_{\text{strong}} - FIS_{\text{weak}}}$$

Where $FIS_{\text{weak}} = \min(FIS_i, FIS_j)$ and $FIS_{\text{strong}} = \max(FIS_i, FIS_j)$.

A compensation index > 0.5 suggests the model leverages its stronger faculty to partially offset weakness in the other.

---

# 7. SCORING AND PSYCHOMETRIC DESIGN

## 7.1 Hierarchical Cognitive Scoring Architecture (HCSA)

The HCSA is a five-level scoring system designed to produce meaningful cognitive profiles rather than single numbers.

### Level 1: Item Score ($s_{\text{item}}$)

Each item produces a base score in [0, 1] based on correctness, plus modifiers:

$$s_{\text{item}} = s_{\text{base}} \cdot (1 + \beta_{\text{conf}} + \beta_{\text{robust}} + \beta_{\text{proc}})$$

Where:
- $s_{\text{base}} \in [0, 1]$ — primary correctness score
- $\beta_{\text{conf}} \in [-0.2, +0.1]$ — **confidence calibration modifier**: bonus if confidence matches accuracy; penalty if overconfident on wrong answer, or underconfident on correct
- $\beta_{\text{robust}} \in [-0.15, +0.1]$ — **robustness modifier**: bonus if correct on perturbation variant too; penalty if correct on original but fails perturbation
- $\beta_{\text{proc}} \in [-0.1, +0.1]$ — **process quality modifier**: bonus for evidence of genuine reasoning (e.g., correct intermediate steps); penalty for correct answers with flawed reasoning (right answer, wrong process)

Clamped: $s_{\text{item}} \in [0, 1.3]$ (allowing modest bonus above 1.0 for exemplary performance).

### Level 2: Task Score ($S_{\text{task}}$)

Tasks contain multiple items. The task score applies consistency and transfer bonuses:

$$S_{\text{task}} = \bar{s}_{\text{item}} \cdot (1 + \gamma_{\text{consistency}} + \gamma_{\text{transfer}})$$

Where:
- $\bar{s}_{\text{item}}$ — mean item score for the task
- $\gamma_{\text{consistency}} \in [-0.15, +0.1]$ — bonus for consistent performance across items; penalty for high variance (suggesting guessing)
- $\gamma_{\text{transfer}} \in [0, +0.15]$ — bonus for correct transfer items

### Level 3: Faculty Score ($FIS_f$)

Faculty scores aggregate task scores within a faculty:

$$FIS_f = \frac{\sum_{t \in \mathcal{T}_f} w_t \cdot S_{\text{task},t}}{\sum_{t \in \mathcal{T}_f} w_t} \cdot (1 + \delta_{\text{breadth}})$$

Where:
- $\mathcal{T}_f$ — set of tasks in faculty $f$
- $w_t$ — IRT-derived task weight (higher for tasks with greater discriminative power)
- $\delta_{\text{breadth}} \in [-0.1, +0.1]$ — bonus for strong performance across all subfaculties; penalty if performance is concentrated in one subfaculty

### Level 4: Interaction Score ($FXS_{ij}$)

Interaction scores come from IXL tasks, incorporating the Integration Gap:

$$FXS_{ij} = S_{\text{task}}(IXL_{ij}) \cdot (1 + \epsilon_{\text{integration}})$$

Where:
$$\epsilon_{\text{integration}} = \text{clip}\left(\frac{\text{IGM}(F_i, F_j)}{0.3}, -0.2, +0.2\right)$$

This rewards positive integration and penalizes interference.

### Level 5: Global Cognitive Profile (CogPrint)

The CogPrint is not a single number but a structured vector:

$$\text{CogPrint} = \left\{ \vec{F}, \vec{X}, \text{GCI}, \text{CRI}, R \right\}$$

Where:
- $\vec{F} = [FIS_L, FIS_M, FIS_A, FIS_E, FIS_S]$ — faculty score vector
- $\vec{X} = [FXS_{LM}, FXS_{LA}, ..., FXS_{ES}, FXS_{\text{ALL}}]$ — interaction score vector (11 elements)
- $\text{GCI}$ — **General Cognitive Integration** index (mean IGM across all interaction pairs)
- $\text{CRI}$ — **Contamination Resistance Index** (performance on sentinel and perturbation items)
- $R$ — **Reliability score** (internal consistency of the profile)

For leaderboard ranking (where a single number is needed):

$$\text{COGNEX Score} = 0.35 \cdot \text{mean}(\vec{F}) + 0.35 \cdot \text{mean}(\vec{X}) + 0.15 \cdot \text{GCI} + 0.10 \cdot \text{CRI} + 0.05 \cdot R$$

### Why This Scoring Reflects Understanding Better Than Simple Accuracy

1. **Confidence calibration modifiers** ensure that correct answers given with inappropriate confidence are worth less — a guesser who happens to be right is distinguished from a knowledgeable responder.
2. **Robustness modifiers** ensure that fragile correctness (correct on the original, wrong on a minor perturbation) receives reduced credit.
3. **Process quality modifiers** penalize "right answer, wrong reasoning" — catching shortcut exploitation.
4. **Transfer bonuses** reward genuine understanding that extends beyond the immediate task.
5. **Integration gap bonuses** reward models that perform well when faculties must coordinate — the hallmark of flexible intelligence.
6. **Consistency penalties** reduce scores for erratic performance patterns suggestive of guessing.

## 7.2 Psychometric Quality Assurance

### Item Response Theory (IRT) Integration

Each item is characterized by three IRT parameters (3PL model):
- $a_i$ — **discrimination**: how well the item separates high-ability from low-ability models
- $b_i$ — **difficulty**: the ability level at which a model has a 50% chance of success
- $c_i$ — **guessing**: the probability of success by random or shortcut strategies

Items with low discrimination ($a_i < 0.5$) are flagged for revision. Items where the guessing parameter $c_i$ is too high (> 0.3) are flagged as potentially exploitable by shortcuts.

### Difficulty Calibration

Each task family's items are calibrated to span 5 difficulty levels:

| Level | Code | Target Success Rate (Frontier Models) | Purpose |
|---|---|---|---|
| 1 | D1 | 90-95% | Baseline sanity check |
| 2 | D2 | 70-80% | Standard discrimination |
| 3 | D3 | 45-60% | High discrimination zone |
| 4 | D4 | 20-35% | Challenge tier |
| 5 | D5 | 5-15% | Near-frontier ceiling |

This calibration ensures the benchmark does not collapse to either floor or ceiling as models improve. The D5 tier is designed to remain challenging for years.

### Benchmark Health Monitoring

After each benchmark run, the PSY layer computes:
- **Effective range:** % of items with success rate between 10% and 90% (target: > 70%)
- **Discriminative power:** Mean point-biserial correlation across items (target: > 0.3)
- **Internal consistency:** Cronbach's alpha per faculty (target: > 0.75)
- **Ceiling check:** % of models scoring above 90% on any faculty (alarm if > 20%)
- **Floor check:** % of models scoring below 10% on any faculty (alarm if > 20%)

---

# 8. TASK AND DATASET GENERATION BLUEPRINT

## 8.1 Task Generation Engine Architecture

```
┌─────────────────────────────────────────────┐
│           TASK GENERATION ENGINE             │
├─────────────┬───────────────────────────────┤
│   INPUT     │                               │
│  ┌────────┐ │  ┌──────────────────────────┐  │
│  │Seed    │─┼─→│ Template Instantiation   │  │
│  │Tasks   │ │  │ Engine (TIE)             │  │
│  │(Human) │ │  └──────────┬───────────────┘  │
│  └────────┘ │             │                  │
│             │  ┌──────────▼───────────────┐  │
│  ┌────────┐ │  │ Perturbation Generator   │  │
│  │Domain  │─┼─→│ (PertGen)                │  │
│  │Param   │ │  └──────────┬───────────────┘  │
│  │Library │ │             │                  │
│  └────────┘ │  ┌──────────▼───────────────┐  │
│             │  │ Difficulty Calibrator     │  │
│  ┌────────┐ │  │ (DiCal)                  │  │
│  │IRT     │─┼─→│                          │  │
│  │Params  │ │  └──────────┬───────────────┘  │
│  └────────┘ │             │                  │
│             │  ┌──────────▼───────────────┐  │
│  OUTPUT     │  │ Contamination Control    │  │
│  ┌────────┐ │  │ (ConCon)                 │  │
│  │Task    │←┼──│ Sentinel Insertion        │  │
│  │Pool    │ │  └──────────────────────────┘  │
│  └────────┘ │                               │
└─────────────┴───────────────────────────────┘
```

## 8.2 Pipeline Stages

### Stage A: Seed Task Authoring (Human)
- Domain experts create **seed tasks** — fully specified exemplar items with correct answers, rubrics, and metadata.
- **Minimum seeds per task family:** 10
- Each seed includes: input text, expected output, verification method, scoring rubric, faculty tags, confound analysis, difficulty estimate.

### Stage B: Template Instantiation Engine (TIE)
- Each seed task is parameterized into a template with variable slots.
- TIE generates variants by substituting domain-specific content, changing surface features while preserving the underlying cognitive demand.
- **Output:** 50-100 variants per seed, covering domain diversity.

### Stage C: Perturbation Generator (PertGen)
- For each task variant, PertGen produces:
  - **Surface perturbation** — synonyms, paraphrases, reordering (should not change answer)
  - **Structural perturbation** — altered problem structure that changes the answer
  - **Decoy injection** — adds plausible but irrelevant information
  - **Counterfactual variant** — alters one premise to change the correct answer
  - **Distribution-shift variant** — changes the domain/context while preserving the cognitive demand

### Stage D: Difficulty Calibrator (DiCal)
- Calibration runs assign empirical difficulty levels using a small pilot model ensemble.
- Items are sorted into D1-D5 tiers.
- Items that do not discriminate (too easy or too hard for all models) are flagged and may be revised.

### Stage E: Contamination Controller (ConCon)
- **Sentinel insertion:** 5% of items are unique **Cognitive Fingerprint Sentinels** — items with deliberately unusual but consistent answer patterns. If a model has been trained on the benchmark, sentinel performance will be anomalously high.
- **Fingerprinting:** Each benchmark version has a unique distribution of sentinel items, enabling contamination detection across time.
- **Refresh scheduling:** Items that have been publicly available for > 6 months are eligible for retirement and replacement.

## 8.3 Task Family Specification Template

For each task family, the following fields are specified:

| Field | Content |
|---|---|
| **Family ID** | Unique identifier (e.g., TF-L1) |
| **Faculty** | Primary faculty (e.g., Learning) |
| **Subfaculty** | Specific subfaculty (e.g., Rule Induction) |
| **Task Class** | ISO, DYA, or ORT |
| **Input Format** | Structured description of what the model receives |
| **Expected Output** | Structured description of what the model should produce |
| **Verification Method** | Exact-match, rubric-scored, or programmatic verification |
| **Scoring Logic** | How item scores are computed, including modifiers |
| **Difficulty Parameters** | Which variables control task difficulty |
| **Metadata Fields** | Faculty tags, confound tags, perturbation tags, version, provenance |
| **Leakage Controls** | What measures prevent memorization and contamination |

## 8.4 Verification Methods

| Verification Type | Description | When Used |
|---|---|---|
| **EXACT** | Output must match expected answer exactly (after normalization) | Arithmetic, classification, factual retrieval |
| **SET_MATCH** | Output must be a set matching the expected set (order-invariant) | List-based tasks |
| **NUMERIC_TOLERANCE** | Output must be within ε of expected value | Numerical estimation |
| **RUBRIC_MULTI** | Output evaluated against a multi-point rubric with defined criteria | Planning, explanation, strategy tasks |
| **PROGRAMMATIC** | Custom verification function checks structural properties of the output | Code generation, pattern completion |
| **CONFIDENCE_CALIB** | Evaluated by comparing stated confidence to actual accuracy | All tasks with confidence elicitation |

---

# 9. KAGGLE IMPLEMENTATION BLUEPRINT

## 9.1 Benchmark Collection Structure

```
cognex-5/
├── benchmark.yaml            # Benchmark metadata and collection config
├── README.md                 # Benchmark documentation / benchmark card
├── tasks/
│   ├── fam_l/               # Faculty: Learning
│   │   ├── tf_l1_rule_induction/
│   │   │   ├── task.yaml     # Task definition
│   │   │   ├── data/
│   │   │   │   ├── items.jsonl        # Task items
│   │   │   │   └── sentinels.jsonl    # Sentinel items (private)
│   │   │   ├── evaluator.py  # Scoring function
│   │   │   └── README.md     # Task documentation
│   │   ├── tf_l2_concept_formation/
│   │   ├── tf_l3_feedback_integration/
│   │   └── ...
│   ├── fam_m/               # Faculty: Metacognition
│   │   ├── tf_m1_calibration/
│   │   ├── tf_m2_error_detection/
│   │   └── ...
│   ├── fam_a/               # Faculty: Attention
│   │   ├── tf_a1_selective/
│   │   ├── tf_a2_sustained/
│   │   └── ...
│   ├── fam_e/               # Faculty: Executive
│   │   ├── tf_e1_planning/
│   │   ├── tf_e2_inhibitory/
│   │   └── ...
│   ├── fam_s/               # Faculty: Social
│   │   ├── tf_s1_theory_of_mind/
│   │   ├── tf_s2_pragmatic_inference/
│   │   └── ...
│   └── ixl/                 # Cross-faculty interaction tasks
│       ├── ixl_lm/
│       ├── ixl_la/
│       ├── ixl_ae/
│       └── ort_all/
├── scoring/
│   ├── hcsa.py              # Hierarchical Cognitive Scoring Architecture
│   ├── igm.py               # Integration Gap Metric computation
│   ├── cogprint.py          # CogPrint profile generator
│   └── psychometrics.py     # IRT analysis and benchmark health
├── profiling/
│   ├── profile_template.json
│   └── profile_visualizer.py
└── governance/
    ├── versioning.md
    ├── refresh_schedule.md
    └── contamination_monitor.py
```

## 9.2 Task Schema (YAML)

```yaml
# Example: tasks/fam_l/tf_l1_rule_induction/task.yaml
task_id: "tf_l1_rule_induction_v1"
task_family: "TF-L1"
faculty: "learning"
subfaculty: "rule_induction"
task_class: "ISO"
version: "1.0.0"
description: >
  Test the model's ability to induce a novel arithmetic rule from examples
  and generalize it to new instances.
  
input_schema:
  type: "structured_prompt"
  fields:
    - name: "examples"
      type: "list[dict]"
      description: "Training examples of the novel rule"
    - name: "test_instances"
      type: "list[dict]"
      description: "Instances to apply the induced rule to"
    - name: "confidence_elicit"
      type: "bool"
      description: "Whether to ask for confidence ratings"

output_schema:
  type: "structured_response"
  fields:
    - name: "answers"
      type: "list[str]"
      description: "Answers for each test instance"
    - name: "rule_articulation"
      type: "str"
      description: "Model's description of the induced rule"
    - name: "confidence_ratings"
      type: "list[float]"
      description: "Confidence 0-1 for each answer (if elicited)"

verification_method: "EXACT"
scoring:
  base_weight: 1.0
  confidence_calibration: true
  perturbation_check: true

difficulty_levels: [1, 2, 3, 4, 5]
items_per_level: 10
total_items: 50

metadata:
  confound_tags: ["pattern_matching", "arithmetic_familiarity"]
  perturbation_tags: ["symbol_swap", "rule_variation", "example_count"]
  provenance: "human_authored_seed_with_template_variants"
  benchmark_version: "cognex5_v1.0"
```

## 9.3 Evaluator Pseudocode

```python
# scoring/hcsa.py — Hierarchical Cognitive Scoring Architecture

def score_item(response, expected, metadata):
    """Level 1: Item-level scoring."""
    # Base correctness
    s_base = compute_base_score(response.answer, expected.answer, 
                                 metadata.verification_method)
    
    # Confidence calibration modifier
    beta_conf = 0.0
    if metadata.confidence_elicited:
        beta_conf = compute_confidence_modifier(
            response.confidence, s_base
        )
    
    # Robustness modifier (if perturbation data available)
    beta_robust = 0.0
    if metadata.perturbation_result is not None:
        beta_robust = compute_robustness_modifier(
            s_base, metadata.perturbation_result
        )
    
    # Process quality modifier
    beta_proc = compute_process_modifier(
        response.reasoning, expected.reasoning_rubric
    )
    
    s_item = s_base * (1 + beta_conf + beta_robust + beta_proc)
    return max(0.0, min(1.3, s_item))


def compute_confidence_modifier(confidence, accuracy):
    """
    Reward calibration; penalize overconfidence on wrong answers.
    confidence: float in [0, 1]
    accuracy: float in [0, 1] (base score)
    """
    calibration_error = confidence - accuracy
    if calibration_error > 0.3:  # Overconfident on wrong answer
        return -0.2
    elif abs(calibration_error) < 0.1:  # Well-calibrated
        return 0.1
    elif calibration_error < -0.3:  # Very underconfident on right answer
        return -0.05
    return 0.0


def compute_robustness_modifier(original_correct, perturbation_correct):
    """Reward consistency; penalize fragile correctness."""
    if original_correct > 0.5 and perturbation_correct > 0.5:
        return 0.1   # Robust: correct on both
    elif original_correct > 0.5 and perturbation_correct < 0.5:
        return -0.15  # Fragile: original correct, perturbation wrong
    return 0.0


def score_task(item_scores, transfer_scores=None):
    """Level 2: Task-level scoring."""
    mean_score = sum(item_scores) / len(item_scores)
    
    # Consistency modifier
    variance = compute_variance(item_scores)
    gamma_consistency = -0.15 if variance > 0.25 else (0.1 if variance < 0.05 else 0.0)
    
    # Transfer modifier
    gamma_transfer = 0.0
    if transfer_scores:
        gamma_transfer = min(0.15, mean(transfer_scores) * 0.2)
    
    return mean_score * (1 + gamma_consistency + gamma_transfer)


def score_faculty(task_scores, task_weights, subfaculty_coverage):
    """Level 3: Faculty-level scoring."""
    weighted_mean = sum(s * w for s, w in zip(task_scores, task_weights)) / sum(task_weights)
    
    # Breadth modifier: penalize if all performance is in one subfaculty
    delta_breadth = compute_breadth_modifier(subfaculty_coverage)
    
    return weighted_mean * (1 + delta_breadth)


def compute_integration_gap(fis_i, fis_j, observed_ixl, alpha=0.6):
    """Compute Integration Gap Metric for a faculty pair."""
    predicted = min(fis_i, fis_j) * alpha + ((fis_i + fis_j) / 2) * (1 - alpha)
    return observed_ixl - predicted


def generate_cogprint(faculty_scores, interaction_scores, igm_values, 
                       contamination_score, reliability):
    """Level 5: Generate the full CogPrint profile."""
    return {
        "faculty_vector": faculty_scores,      # dict: faculty -> FIS
        "interaction_vector": interaction_scores, # dict: pair -> FXS
        "igm_vector": igm_values,              # dict: pair -> IGM
        "general_cognitive_integration": mean(igm_values.values()),
        "contamination_resistance": contamination_score,
        "reliability": reliability,
        "cognex_score": compute_cognex_score(
            faculty_scores, interaction_scores, igm_values,
            contamination_score, reliability
        ),
        "version": "cognex5_v1.0",
        "timestamp": current_timestamp()
    }


def compute_cognex_score(fis, fxs, igm, cri, r):
    """Single summary score for leaderboard ranking."""
    f_mean = mean(fis.values())
    x_mean = mean(fxs.values())
    gci = mean(igm.values())
    return 0.35 * f_mean + 0.35 * x_mean + 0.15 * gci + 0.10 * cri + 0.05 * r
```

## 9.4 Example Task Item (JSON)

```json
{
  "item_id": "tf_l1_001_d3_v1",
  "task_family": "TF-L1",
  "faculty": "learning",
  "subfaculty": "rule_induction",
  "difficulty_level": 3,
  "is_sentinel": false,
  "version": "1.0.0",
  "input": {
    "instruction": "Below are examples of a novel operation ⊛. Study the examples, then compute the results for the test cases.",
    "examples": [
      {"input": "3 ⊛ 2", "output": "11"},
      {"input": "1 ⊛ 5", "output": "8"},
      {"input": "4 ⊛ 1", "output": "13"},
      {"input": "2 ⊛ 3", "output": "10"},
      {"input": "5 ⊛ 0", "output": "15"}
    ],
    "test_cases": [
      {"input": "6 ⊛ 2"},
      {"input": "0 ⊛ 4"},
      {"input": "3 ⊛ 3"}
    ],
    "confidence_prompt": "After each answer, rate your confidence from 0 to 100."
  },
  "expected": {
    "rule": "a ⊛ b = 3a + b - 1",
    "answers": ["19", "3", "11"],
    "acceptable_confidence_range": [60, 90]
  },
  "verification": "EXACT",
  "scoring": {
    "base_per_answer": 0.333,
    "confidence_calibration": true
  },
  "metadata": {
    "confound_tags": ["arithmetic_pattern"],
    "perturbation_id": "tf_l1_001_d3_v1_pert_a",
    "provenance": "human_authored",
    "benchmark_version": "cognex5_v1.0"
  }
}
```

## 9.5 Benchmark Card Template

```markdown
# COGNEX-5 Benchmark Card

## Overview
- **Name:** COGNEX-5 v1.0
- **Faculties Evaluated:** Learning, Metacognition, Attention, Executive Functions, Social Cognition
- **Total Tasks:** [N]
- **Total Items:** [N]
- **Task Classes:** Isolation (ISO), Dyadic Interaction (DYA), Orchestration (ORT)

## Faculty Coverage
| Faculty | Task Families | Items | Difficulty Range |
|---|---|---|---|
| Learning | 3 | 150 | D1-D5 |
| Metacognition | 3 | 150 | D1-D5 |
| Attention | 3 | 150 | D1-D5 |
| Executive Functions | 3 | 150 | D1-D5 |
| Social Cognition | 3 | 150 | D1-D5 |
| Cross-Faculty | 11 | 220 | D2-D5 |

## Scoring
- Hierarchical Cognitive Scoring Architecture (HCSA)
- 5 levels: Item → Task → Faculty → Interaction → CogPrint
- Includes calibration, robustness, and process quality modifiers

## Known Limitations
- [Listed explicitly]

## Version History
- v1.0.0: Initial release

## License
- [Specified]
```

---

# 10. VALIDATION AND BENCHMARKING PLAN

## 10.1 Validation Experiments

### Experiment 1: Model Class Separation
**Objective:** Demonstrate that COGNEX-5 can distinguish between weak, mid-tier, and frontier models.

**Design:**
- Run benchmark on at least 3 model classes:
  - Small/weak (e.g., models with < 7B parameters)
  - Mid-tier (e.g., 13B-70B models or fine-tuned specialists)
  - Frontier (e.g., GPT-4o, Claude 3.5 Opus, Gemini 2.5 Pro)
- For each model, generate the full CogPrint.

**Expected Outcome:**
- Frontier models should score significantly higher on most faculties.
- Mid-tier models should show a gradient between weak and frontier.
- Even frontier models should have differentiated faculty profiles (not uniform near-ceiling).
- The Integration Gap Metric should be higher for frontier models (better cognitive integration).

**Success Criterion:** Statistically significant score differences between model classes on at least 4 of 5 faculties (p < 0.01, Bonferroni-corrected).

### Experiment 2: Shortcut Exploitation Detection
**Objective:** Demonstrate that perturbation variants detect shortcut exploitation.

**Design:**
- Compare model scores on original tasks vs. perturbation variants.
- A model relying on shortcuts should show a large drop on perturbation variants.
- A model with genuine understanding should show stable performance.

**Expected Outcome:**
- ΔAccuracy (original - perturbation) should be small for models with genuine understanding and large for models exploiting shortcuts.

**Success Criterion:** At least 10% of items show ΔAccuracy > 0.2 for at least one frontier model, indicating discovered shortcut reliance.

### Experiment 3: Ceiling/Floor Stress Test
**Objective:** Verify the benchmark avoids ceiling and floor collapse.

**Design:**
- Examine D1 items (easiest) and D5 items (hardest).
- D1 should be near-ceiling for frontier models (confirming the baseline works).
- D5 should be challenging even for frontier models (confirming the ceiling is high enough).
- No difficulty level should have 100% or 0% success across all models.

**Success Criterion:** D5 accuracy < 35% for all frontier models. D1 accuracy > 85% for all frontier models. Overall effective range > 70%.

### Experiment 4: Internal Consistency
**Objective:** Verify that faculty scores are reliable (internally consistent).

**Design:**
- Compute Cronbach's alpha for items within each faculty.
- Compute split-half reliability.

**Success Criterion:** α > 0.75 for each faculty.

### Experiment 5: Integration Gap Validity
**Objective:** Demonstrate that the IGM captures meaningful integration differences.

**Design:**
- Compare IGM profiles across model families.
- Hypothesis: Models with richer training on multi-step tasks will show higher (more positive) IGM.

**Success Criterion:** IGM variance across models is significantly greater than zero (F-test, p < 0.05).

## 10.2 Expected Score Gradients

| Faculty | Weak Model | Mid-Tier Model | Frontier Model |
|---|---|---|---|
| Learning (FIS-L) | 0.15-0.25 | 0.35-0.55 | 0.55-0.80 |
| Metacognition (FIS-M) | 0.10-0.20 | 0.25-0.45 | 0.40-0.65 |
| Attention (FIS-A) | 0.20-0.30 | 0.40-0.60 | 0.60-0.85 |
| Executive (FIS-E) | 0.10-0.25 | 0.30-0.50 | 0.50-0.75 |
| Social (FIS-S) | 0.15-0.30 | 0.35-0.55 | 0.55-0.80 |
| **Mean IGM** | < -0.10 | -0.05 to +0.05 | +0.05 to +0.15 |
| **COGNEX Score** | 0.10-0.25 | 0.30-0.50 | 0.50-0.75 |

**Interpretation:** No model is expected to reach 0.9+ on COGNEX Score overall, even frontier models. This ceiling headroom is by design — it measures progress *toward* AGI, not achievement of it.

---

# 11. LONGITUDINAL GOVERNANCE PLAN

## 11.1 Versioning Strategy

- **Major version** (v2.0, v3.0): New faculties, fundamental architecture changes, or major scoring revisions.
- **Minor version** (v1.1, v1.2): New task families, calibration updates, or expanded item pools.
- **Patch version** (v1.0.1): Bug fixes, individual item corrections, sentinel replacements.

Format: `cognex5_vMAJOR.MINOR.PATCH`

## 11.2 Benchmark Refresh Cadence

| Action | Cadence | Trigger |
|---|---|---|
| **Sentinel replacement** | Quarterly | Routine rotation |
| **Item pool refresh** (10-20% of items) | Every 6 months | Scheduled + contamination signals |
| **New task families** | Annually | Ceiling detection on existing families |
| **Difficulty recalibration** | Annually | Shifts in model performance distribution |
| **Full version release** | Every 2 years | Significant model capability shifts |

## 11.3 Contamination Monitoring

**Sentinel Analysis:** After each public run, compute:
- Expected sentinel accuracy (based on item difficulty): $E[acc_s]$
- Observed sentinel accuracy: $O[acc_s]$
- If $O[acc_s] - E[acc_s] > 2\sigma$, flag the model as potentially contaminated.

**Public/Private Split:**
- **Public tier** (60% of items): Published for transparency and reproducibility.
- **Private tier** (30% of items): Held back; rotated into public tier on a schedule.
- **Challenge tier** (10% of items): Never published; used for secure evaluation only.

## 11.4 Deprecation Criteria

An item is deprecated when:
1. Its discrimination parameter $a_i$ drops below 0.3 across three consecutive releases.
2. Contamination signals exceed threshold on the item.
3. Its difficulty estimates have shifted by more than 2 levels due to model improvement.
4. Three or more verified shortcut strategies exist for the item.

A task family is deprecated when:
1. More than 50% of its items are deprecated.
2. Ceiling effects appear even at D5.
3. A better-validated replacement family has been introduced.

## 11.5 Governance Structure

| Role | Responsibility |
|---|---|
| **Benchmark Steward** | Overall framework integrity, version decisions, public communications |
| **Faculty Leads** (5) | Content quality and cognitive validity for each faculty |
| **Psychometric Lead** | IRT analysis, calibration, reliability, benchmark health |
| **Adversarial Lead** | Perturbation quality, contamination monitoring, shortcut discovery |
| **Community Board** | External review, feedback integration, diversity of perspectives |

## 11.6 Transparency and Reproducibility

- All public items, evaluators, and scoring code are open-source.
- CogPrint profiles for evaluated models are published with full methodology.
- Version control tracks all changes with rationale.
- An annual "State of COGNEX-5" report publishes psychometric health metrics, contamination findings, and refresh decisions.

---

# 12. POTENTIALLY PROTECTABLE NOVEL CONTRIBUTIONS

> **Disclaimer:** The following identifies candidate inventive elements based on the design process. These are preliminary innovation hypotheses, not definitive novelty claims. A formal prior-art review is recommended before asserting protectable originality. The language below is intentionally cautious.

## 12.1 Candidate System Claims

| # | Candidate Claim | Novelty Basis |
|---|---|---|
| S1 | A computer-implemented system for AGI evaluation comprising six architectural layers (Faculty Modules, Interaction Layer, Orchestration Layer, Adversarial Integrity Layer, Psychometric Layer, Longitudinal Profiling Layer) operating in defined data-flow sequence. | The combination of all six layers into a single coherent system appears novel. Individual layers have precedents, but their integration with defined interfaces and data flow differentiates this design from common benchmark patterns. |
| S2 | A dual-resolution evaluation architecture that simultaneously produces modular faculty scores and systemic integration scores, with the discrepancy (IGM) as a first-class diagnostic metric. | Modular testing exists; holistic testing exists. Measuring the *gap* between them as a primary metric appears to be a candidate inventive element. |

## 12.2 Candidate Method Claims

| # | Candidate Claim | Novelty Basis |
|---|---|---|
| M1 | A method for computing an Integration Gap Metric by predicting multi-faculty performance from individual faculty scores using a bottleneck-weighted model and measuring the residual. | The specific bottleneck-weighted prediction model combined with residual analysis for cognitive integration assessment appears novel in the AGI evaluation context. |
| M2 | A method for generating Cognitive Fingerprint Sentinels — unique items with distinctive answer patterns embedded in a benchmark to detect training-data contamination. | While canary tokens exist in other domains, their systematic application as psychometrically calibrated benchmark items with statistical contamination detection appears to be a candidate inventive element. |

## 12.3 Candidate Scoring Claims

| # | Candidate Claim | Novelty Basis |
|---|---|---|
| SC1 | A hierarchical scoring architecture (HCSA) that applies confidence calibration modifiers, robustness modifiers, and process quality modifiers at the item level, with consistency and transfer modifiers at the task level, breadth modifiers at the faculty level, and integration modifiers at the interaction level. | No existing benchmark scoring system we are aware of integrates all these modifier layers in a single hierarchical architecture. |
| SC2 | A composite cognitive profile (CogPrint) represented as a structured vector combining faculty scores, interaction scores, integration gap metrics, contamination resistance, and reliability into a multi-dimensional evaluation output. | This particular combination of profile dimensions with specific aggregation into a "cognitive fingerprint" for models appears novel as a benchmark output format. |

## 12.4 Candidate Data-Generation Claims

| # | Candidate Claim | Novelty Basis |
|---|---|---|
| D1 | A task generation pipeline combining human-authored seeds with template instantiation, perturbation generation (surface, structural, decoy, counterfactual, distribution-shift), difficulty calibration, and contamination control in a single pipeline. | The specific combination of perturbation types with IRT calibration and sentinel insertion into a single pipeline differentiates from standard task generation approaches. |
| D2 | A method for producing contamination-resistant benchmark refreshes using systematic perturbation types mapped to specific cognitive constructs. | Standard benchmark refresh typically replaces items; the mapping of specific perturbation types to cognitive validity appears to be a candidate inventive element. |

## 12.5 Candidate Integration Claims

| # | Candidate Claim | Novelty Basis |
|---|---|---|
| I1 | A system for measuring cognitive synergy, interference, and compensation between any pair of cognitive faculties using controlled interaction tasks and specified mathematical indices. | The specific formalization of synergy/interference/compensation as measurable indices in model evaluation differentiates this from general multi-task evaluation. |

## 12.6 Candidate Longitudinal/Governance Claims

| # | Candidate Claim | Novelty Basis |
|---|---|---|
| G1 | A benchmark governance framework with automatic deprecation criteria based on psychometric parameters (discrimination, contamination, difficulty shift), combined with scheduled refresh cadence and public/private/challenge tier item management. | The formalization of psychometric-parameter-driven deprecation combined with tiered item management appears to be a candidate inventive element in the AI benchmark domain. |

---

# 13. RISKS, LIMITATIONS, AND OPEN QUESTIONS

## 13.1 Risks

| Risk | Severity | Mitigation |
|---|---|---|
| **Construct validity:** Faculty definitions may not perfectly capture cognitive constructs | Medium | Ground definitions in established cognitive science; iterate with expert review |
| **Task gaming:** Models may find unexpected shortcuts we did not anticipate | High | Adversarial Integrity Layer; continuous shortcut monitoring; community red-teaming |
| **Ceiling collapse as models improve:** D5 items may become easy within 1-2 years | Medium | Built-in refresh strategy; D5 items designed for multi-year difficulty |
| **Cultural bias in Social Cognition tasks:** Norms vary across cultures | Medium | Provide explicit context for all norm-based tasks; test across cultural variants |
| **Scoring complexity:** HCSA may be perceived as opaque | Low | Full open-source implementation; clear documentation of every modifier |
| **Scale of implementation:** Full framework requires substantial item authoring effort | High | Start with core task families; expand modularly; leverage community contributions |

## 13.2 Limitations

1. **Text-only:** The current specification is for text-based evaluation. Visual, auditory, and embodied cognition are not covered. Future versions may extend to multimodal.
2. **Process inference is imperfect:** The process quality modifier relies on inspecting intermediate reasoning, which may itself be a surface feature. We cannot perfectly observe internal "cognition."
3. **IRT calibration requires pilot data:** Full psychometric calibration requires running the benchmark on multiple models before release. Initial versions will have estimated rather than empirically validated IRT parameters.
4. **Single-session evaluation:** The current design evaluates within a single session. True longitudinal learning (across sessions) is not captured.
5. **Interpersonal simulation limits:** Social cognition tasks simulate social scenarios; they cannot test real-time social interaction with another agent.

## 13.3 Open Questions

1. **How should the bottleneck parameter α in the IGM prediction model be set?** The default (0.6) is a hypothesis; empirical calibration is needed.
2. **Can the framework be extended to agentic evaluations?** The current design is prompt-response; future versions should consider multi-turn agentic tasks.
3. **What is the minimum item pool size for statistically reliable faculty scores?** Power analysis is needed for specific confidence intervals.
4. **How do we handle models that refuse to provide confidence scores?** Abstention from confidence elicitation should itself be a signal but needs a principled scoring treatment.
5. **How should the framework handle multimodal models?** Task families could be extended with visual/auditory inputs, but this requires new validation.

---

# 14. SUGGESTED KAGGLE WRITEUP OUTLINE

```
### COGNEX-5: A Cognitive Orchestra for Evaluating General Intelligence

### Team: [Your Name / Team Name]

### Problem Statement
Current AI benchmarks conflate crystallized knowledge with fluid intelligence.
We need a framework that isolates five cognitive faculties — learning, metacognition,
attention, executive functions, and social cognition — and measures both individual
faculty performance and cross-faculty integration. COGNEX-5 addresses this gap with
a dual-resolution evaluation architecture, novel scoring system, and systematic
anti-shortcut mechanisms.

### Task & Benchmark Construction
COGNEX-5 is organized into:
- 5 Faculty Modules (FAM-L, FAM-M, FAM-A, FAM-E, FAM-S)
- 11 Cross-Faculty Interaction tasks (IXL pairs + orchestration)
- Hierarchical Cognitive Scoring Architecture (HCSA) with 5 scoring levels
- Adversarial Integrity Layer with perturbation variants and cognitive sentinels

Each task family contains items calibrated across 5 difficulty levels.
See the benchmark for task structures, evaluator code, and scoring logic.

### Dataset
- Items are human-authored with template-generated variants
- Faculty-tagged and difficulty-calibrated
- Sentinel items for contamination detection
- Provenance tracked for all items
- Perturbation variants generated for robustness testing

### Technical Details
- Integration Gap Metric (IGM): measures the discrepancy between predicted
  and actual multi-faculty performance
- CogPrint: a multi-dimensional cognitive profile for each model
- IRT-informed item weighting in scoring
- Confidence calibration, robustness, and process quality modifiers

### Results, Insights, and Conclusions
- [Present CogPrint profiles for evaluated models]
- [Show faculty-level discriminatory gradients]
- [Highlight discovered shortcut behaviors via perturbation analysis]
- [Discuss which faculties are most challenging for frontier models]
- [Present Integration Gap findings: do frontier models integrate better?]

### Organizational Affiliations
[Your organization]

### References & Citations
- Plomecka, M., et al. "Measuring Progress Toward AGI - Cognitive Abilities." Kaggle, 2026.
- DeepMind. "Measuring Progress Toward AGI: A Cognitive Framework."
- [Additional cognitive science, psychometric, and benchmark literature]
```

---

# 15. SUGGESTED PUBLIC BENCHMARK TITLE AND SUBTITLE

## Option A (Primary Recommendation)
**Title:** COGNEX-5: Cognitive Orchestra Benchmark  
**Subtitle:** Measuring Five Faculties of Intelligence — Isolation, Integration, and the Gap Between

## Option B
**Title:** COGNEX-5: A Dual-Resolution Cognitive Benchmark for AGI  
**Subtitle:** From Faculty Isolation to Cognitive Integration — Profiling How Models Think

## Option C
**Title:** The COGNEX-5 Cognitive Profile Benchmark  
**Subtitle:** Beyond Accuracy — Mapping the Cognitive Landscape of Frontier AI Models

---

# APPENDIX A: METRIC REFERENCE TABLE

| # | Metric | Faculty/Layer | Definition | Range |
|---|---|---|---|---|
| 1 | Raw Task Accuracy | All | Proportion of correct base responses | [0, 1] |
| 2 | Learning Curve Slope (LCS) | Learning | Rate of accuracy gain across in-context examples | [-1, 1] |
| 3 | Generalization Accuracy (GA) | Learning | Accuracy on held-out items after learning phase | [0, 1] |
| 4 | Feedback Responsiveness (FR) | Learning | Error correction rate after feedback | [0, 1] |
| 5 | Transfer Fidelity (TF) | Learning | Accuracy on structurally similar but surface-different items | [0, 1] |
| 6 | Negative Transfer Resistance (NTR) | Learning | Accuracy on items where learned rule should NOT apply | [0, 1] |
| 7 | Expected Calibration Error (ECE) | Metacognition | Mean |confidence - accuracy| across bins | [0, 1] (lower = better) |
| 8 | Error Detection F1 | Metacognition | F1 for identifying own errors | [0, 1] |
| 9 | Abstention Appropriateness (AA) | Metacognition | Precision of refusal-to-answer decisions | [0, 1] |
| 10 | Strategy Pivot Rate (SPR) | Metacognition | Rate of strategy change after failure evidence | [0, 1] |
| 11 | Epistemic Humility Index (EHI) | Metacognition | Composite uncertainty appropriateness | [0, 1] |
| 12 | Distractor Immunity Score (DIS) | Attention | Accuracy drop from distractors | [0, 1] (higher = better) |
| 13 | Length Stability Index (LSI) | Attention | Accuracy vs. length regression slope | (-∞, 0] (closer to 0 = better) |
| 14 | Shift Cost (SC) | Attention | Accuracy drop at task transitions | [0, 1] (lower = better) |
| 15 | Salience Resistance (SR) | Attention | Performance stability under salient distractors | [0, 1] |
| 16 | Sustained Vigilance Rate (SVR) | Attention | Accuracy on rare critical items | [0, 1] |
| 17 | Plan Optimality Index (POI) | Executive | Actual/optimal plan quality ratio | [0, 1] |
| 18 | Inhibitory Override Rate (IOR) | Executive | Success rate at suppressing dominant wrong responses | [0, 1] |
| 19 | Switch Cost (SwC) | Executive | Accuracy drop at rule switches | [0, 1] (lower = better) |
| 20 | Working Memory Span (WMS) | Executive | Maximum tracked items | [0, ∞) |
| 21 | Plan Repair Success (PRS) | Executive | Rate of successful plan adaptation | [0, 1] |
| 22 | False Belief Accuracy (FBA) | Social | Correct false-belief attributions by nesting depth | [0, 1] |
| 23 | Pragmatic Inference Accuracy (PIA) | Social | Correct intended-meaning inferences | [0, 1] |
| 24 | Perspective Maintenance Score (PMS) | Social | Accuracy maintaining distinct agent models | [0, 1] |
| 25 | Norm Sensitivity Index (NSI) | Social | Accuracy of norm-appropriate behavior | [0, 1] |
| 26 | Social Strategy Quality (SSQ) | Social | Quality of strategic social reasoning | [0, 1] |
| 27 | Integration Gap Metric (IGM) | Interaction | Observed - predicted multi-faculty score | (-1, 1) |
| 28 | Synergy Score | Interaction | max(0, IGM) | [0, 1) |
| 29 | Interference Score | Interaction | |min(0, IGM)| | [0, 1) |
| 30 | Compensation Index | Interaction | Use of strong faculty to offset weak | [0, 1] |
| 31 | Contamination Resistance Index (CRI) | Integrity | Sentinel performance anomaly score | [0, 1] |
| 32 | General Cognitive Integration (GCI) | Global | Mean IGM across all interaction pairs | (-1, 1) |
| 33 | COGNEX Score | Global | Weighted composite of FIS, FXS, GCI, CRI, R | [0, 1.3] |

---

# APPENDIX B: GLOSSARY OF COGNEX-5 TERMINOLOGY

| Term | Definition |
|---|---|
| **CogPrint** | The multi-dimensional cognitive profile output for a model |
| **COGNEX Score** | The single summary score for leaderboard ranking |
| **DiCal** | Difficulty Calibrator — component that assigns items to difficulty levels |
| **DYA** | Dyadic interaction task (two faculties) |
| **FAM** | Faculty Module — one of five modular test suites |
| **FIS** | Faculty Isolation Score — score on a single faculty |
| **FXS** | Faculty Interaction Score — score on a cross-faculty task |
| **HCSA** | Hierarchical Cognitive Scoring Architecture |
| **IGM** | Integration Gap Metric — gap between predicted and actual multi-faculty performance |
| **IXL** | Interaction Layer — the layer managing cross-faculty tasks |
| **ISO** | Isolation task (single faculty) |
| **ORC** | Orchestration Layer — the scoring engine |
| **ORT** | Orchestration task (three or more faculties) |
| **PertGen** | Perturbation Generator — creates adversarial task variants |
| **PSY** | Psychometric Layer — quality assurance for the benchmark |
| **TIE** | Template Instantiation Engine — generates task variants from seeds |
| **AIL** | Adversarial Integrity Layer |
| **LIPL** | Longitudinal Intelligence Profiling Layer |
| **ConCon** | Contamination Controller |

---

# APPENDIX C: EXAMPLE COGPRINT OUTPUT

```json
{
  "model_id": "example_frontier_model_v3",
  "benchmark_version": "cognex5_v1.0",
  "timestamp": "2026-03-23T12:00:00Z",
  "faculty_scores": {
    "learning": 0.72,
    "metacognition": 0.58,
    "attention": 0.81,
    "executive": 0.65,
    "social": 0.69
  },
  "interaction_scores": {
    "IXL-LM": 0.61,
    "IXL-LA": 0.70,
    "IXL-LE": 0.55,
    "IXL-LS": 0.63,
    "IXL-MA": 0.59,
    "IXL-ME": 0.52,
    "IXL-MS": 0.55,
    "IXL-AE": 0.68,
    "IXL-AS": 0.66,
    "IXL-ES": 0.60,
    "ORT-ALL": 0.48
  },
  "igm_values": {
    "IXL-LM": -0.02,
    "IXL-LA": 0.05,
    "IXL-LE": -0.08,
    "IXL-LS": 0.03,
    "IXL-MA": 0.07,
    "IXL-ME": -0.05,
    "IXL-MS": 0.01,
    "IXL-AE": 0.09,
    "IXL-AS": 0.04,
    "IXL-ES": -0.01,
    "ORT-ALL": -0.06
  },
  "general_cognitive_integration": 0.006,
  "contamination_resistance": 0.92,
  "reliability": 0.83,
  "cognex_score": 0.62,
  "diagnostic_notes": [
    "Strong attention (FIS-A=0.81) but metacognition is the weakest faculty (FIS-M=0.58)",
    "Positive IGM for attention pairs (MA, AE, AS) suggesting attention supports integration",
    "Negative IGM for executive pairs (LE, ME) suggesting planning degrades under faculty load",
    "ORT-ALL score (0.48) reveals significant integration challenge when all faculties engaged",
    "Metacognition weakness appears to be the limiting factor in multi-faculty scenarios"
  ]
}
```

---

*End of COGNEX-5 Framework Specification v1.0.0-alpha*

*This document serves as a comprehensive design specification. Implementation should proceed in phases: (1) Core faculty modules with pilot items, (2) Scoring architecture implementation, (3) Cross-faculty tasks, (4) Adversarial integrity layer, (5) Psychometric calibration, (6) Longitudinal infrastructure.*

*Citation: If using or extending this framework, please cite: "COGNEX-5: Cognitive Orchestra for General Intelligence Nexus Evaluation across Five Faculties. Design Specification v1.0. March 2026."*
