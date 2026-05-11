# COGNEX-5: Cognitive Orchestra Nexus for Evaluating General Intelligence

## Overview

**COGNEX-5** is a psychometrically grounded benchmark that evaluates large language models across five cognitive faculties drawn from human cognitive psychology, rather than testing narrow task performance (code, math, trivia). It asks a fundamentally different question from traditional benchmarks: **do LLMs exhibit the same cognitive architecture that underlies human general intelligence?**

---

## What It Measures

| Faculty | Abbr | What It Probes |
|---|---|---|
| Learning & Generalisation | **L** | Novel pattern acquisition, transfer to unseen contexts |
| Executive Function | **E** | Planning, inhibition, cognitive flexibility |
| Attention & Working Memory | **A** | Selective focus, n-back recall, dual-task management |
| Metacognition & Self-Monitoring | **M** | Confidence calibration, error detection, self-correction |
| Social Cognition | **S** | Theory of mind, pragmatic inference, perspective-taking |

---

## How It Works

- **1,500 items** across **15 task families** (3 per faculty), each at **5 calibrated difficulty levels** (D1–D5).
- **Hierarchical Cognitive Scoring Architecture (HCSA):**
  - **Level 1 — Item Scores:** Base correctness enhanced by confidence, robustness, and process-quality bonuses.
  - **Level 2 — Task Family Scores:** Aggregated item scores with consistency and transfer modifiers.
  - **Level 3 — Faculty Intelligence Scores (FIS):** IRT-weighted task family scores with breadth modifier.
  - **Level 4 — CogPrint:** A 5-dimensional cognitive profile vector (L, E, A, M, S).
  - **Level 5 — CogNEx Composite:** A single scalar (0.0–1.0) combining faculty means, cross-faculty transfer, generality, cognitive resilience, and robustness.
- **8 rubric types** score not just correctness but also confidence calibration, robustness under perturbation, and process quality.
- **Pass threshold:** FIS ≥ 0.50 per faculty *and* CogNEx ≥ 0.50 overall.

---

## Key Findings (30 LLMs Evaluated)

### No Model Passes Overall

| Rank | Model | CogNEx |
|---|---|---|
| 1 | GPT-5.4 | 0.318 |
| 2 | GPT-5.4 Mini | 0.299 |
| 3 | Gemini 2.5 Flash | 0.290 |
| 4 | GPT-OSS-20B | 0.289 |
| 5 | GPT-OSS-120B | 0.283 |
| … | … | … |
| 30 | DeepSeek-R1 | 0.165 |

> **All 30 models fail** the CogNEx ≥ 0.50 threshold.

### Faculty-Level Results

| Faculty | Mean FIS | Models Passing (≥ 0.50) |
|---|---|---|
| Learning (L) | 0.007 | 0 / 30 |
| Executive (E) | 0.328 | 5 / 30 |
| Attention (A) | 0.383 | 11 / 30 |
| Metacognition (M) | 0.253 | 9 / 30 |
| Social Cognition (S) | 0.137 | 0 / 30 |

### Core Insights

1. **Learning is universally near-zero** (μ = 0.007) — no model can acquire and transfer genuinely novel patterns.
2. **Attention is the strongest faculty** (μ = 0.383, 11/30 pass) — models handle structured recall well.
3. **Severe cognitive imbalance:** every model shows a "spiked" profile (strong A/E/M, collapsed L/S) rather than a balanced pentagon.
4. **Difficulty gradient validated:** D1 items are easier than D5 items in Executive, Attention, and Metacognition (Cronbach's α = 0.994).

---

## Why It Matters

Traditional benchmarks (MMLU, HumanEval, GSM8K) measure knowledge recall or domain skill. COGNEX-5 reveals the **cognitive structure** behind model performance. The answer, across 30 frontier models, is clear: **"not yet"** — with Learning & Generalisation as the critical bottleneck separating current LLMs from general intelligence.

---

## Psychometric Validity

| Metric | Value |
|---|---|
| Cronbach's α (internal consistency) | 0.994 |
| Mean point-biserial correlation | 0.559 |
| Items in effective discriminating range | 84% |
| Difficulty levels validated (D1 > D5) | 3 / 5 faculties |

---

## Citation

> COGNEX-5: Cognitive Orchestra Nexus for Evaluating General Intelligence — A psychometrically grounded benchmark evaluating 30 LLMs across five human cognitive faculties.
