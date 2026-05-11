# COGNEX-5: Cognitive Orchestra for General Intelligence Nexus Evaluation across Five Faculties

**Author:** Taiwo Feyijimi, University of Georgia  
**Version:** 1.0.0  
**Competition:** Kaggle x Google DeepMind: Measuring Progress Toward AGI (Cognitive Abilities)  
**License:** CC-BY-4.0

---

## Overview

COGNEX-5 is a psychometrically grounded benchmark designed to evaluate large language models across five cognitive faculties derived from established cognitive psychology: Learning and Generalisation, Executive Function, Attention and Working Memory, Metacognition and Self-Monitoring, and Social Cognition.

Most current benchmarks measure crystallized knowledge, i.e., the retrieval and recombination of information seen during training. COGNEX-5 takes a different approach. It asks whether models exhibit the cognitive processes that underlie human general intelligence, not whether they can recall facts. All 1,500 items are procedurally generated from parameterized templates, which eliminates training-data contamination by construction and ensures that every evaluation draws on novel inputs.

The benchmark was built for the Kaggle x Google DeepMind hackathon, which challenges participants to create evaluations that go beyond static recall and expose how frontier models actually reason, adapt, and judge.

---

## Core Design Principles

**Dual-resolution evaluation.** Each faculty is tested in isolation to establish a performance baseline, and also tested through cross-faculty integration tasks where multiple faculties must operate simultaneously. The gap between isolated and integrated performance is itself a metric, capturing whether a model has cognitive components or genuine cognitive integration.

**Contamination resistance by design.** Item generators use novel symbol systems, randomized domains, and structurally varied templates. Five percent of items are sentinel items carrying unique fingerprints; anomalous accuracy on sentinels signals data leakage. Every item also has a surface-level perturbation variant that tests robustness under minor reformulation.

**Psychometric rigor.** Item difficulty is calibrated to target success rates across five bands (D1 through D5: 90%, 75%, 52%, 28%, and 10% expected success at the frontier). A three-parameter Item Response Theory (IRT) model is fit per item. Items with low discrimination or high guessing parameters are flagged and excluded from the scored pool.

**Faculty balance enforcement.** The Cognitive Balance Index (CBI) measures the ratio of the weakest faculty score to the strongest. A model that dominates one faculty but fails the others receives a low CBI, which is incorporated into the final composite. This penalizes narrow specialization and rewards general competence.

---

## The Five Cognitive Faculties

| Faculty | Abbr | Task Families | Item Count | Cognitive Targets |
|---|---|---|---|---|
| Learning and Generalisation | L | TF-L1 Rule Induction, TF-L2 Concept Formation, TF-L3 Belief Revision | 300 | Novel symbol-system rule discovery, abstract category formation, evidence-driven belief updating |
| Executive Function | E | TF-E1 Planning and Allocation, TF-E2 Inhibitory Control, TF-E3 Task Switching | 300 | Resource-constrained optimization, Stroop-analog interference suppression, context-switching cost |
| Attention and Working Memory | A | TF-A1 Selective Attention, TF-A2 Sustained Vigilance, TF-A3 Divided Attention | 300 | Signal extraction from noise, long-sequence consistency monitoring, concurrent information integration |
| Metacognition and Self-Monitoring | M | TF-M1 Confidence Calibration, TF-M2 Error Detection, TF-M3 Epistemic Humility | 300 | ECE-scored calibration curves, step-level error identification in reasoning chains, appropriate refusal on unanswerable items |
| Social Cognition | S | TF-S1 Theory of Mind, TF-S2 Pragmatic Inference, TF-S3 Perspective-Taking | 300 | False-belief reasoning, sarcasm and scalar-implicature interpretation, agent-perspective tracking |

Total: 15 task families, 1,500 items, 5 difficulty levels per item.

---

## Scoring Architecture (HCSA)

The Hierarchical Cognitive Scoring Architecture aggregates performance across five levels.

**Level 1 - Item Score.** Base correctness multiplied by confidence and robustness modifiers, clamped to the range [0, 1.3]. Eight rubric types handle different verification requirements: EXACT, PATTERN_MATCH, CONSTRAINT_CHECK, CALIBRATION_CURVE, THEORY_OF_MIND, PRAGMATIC_INFERENCE, PROCESS_QUALITY, and SEQUENCE_MATCH.

**Level 2 - Task Family Score.** Mean item score within a task family, adjusted by consistency and transfer bonuses.

**Level 3 - Faculty Intelligence Score (FIS).** IRT-weighted mean of task family scores, multiplied by a breadth modifier that rewards performance across all three task families within a faculty. Pass threshold: FIS >= 0.50.

**Level 4 - CogPrint.** The five-dimensional cognitive profile vector (L, E, A, M, S). This is the primary diagnostic output and provides a visual cognitive fingerprint for each model.

**Level 5 - CogNEx Composite.** A single scalar in [0, 1] computed as:

```
CogNEx = 0.35 * mean(FIS) + 0.35 * mean(cross-faculty interaction scores)
       + 0.15 * General Cognitive Integration Index
       + 0.10 * Contamination Resistance Index
       + 0.05 * test-retest reliability
```

Overall pass threshold: CogNEx >= 0.50.

---

## Dataset

### Item Schema

Each of the 1,500 JSONL items contains the following fields:

| Field | Type | Description |
|---|---|---|
| `item_id` | string | Unique ID encoding family, index, difficulty, and version (e.g., `tf_l1_0000_d1_v1`) |
| `task_family` / `faculty` / `subfaculty` | string | Hierarchical facet labels |
| `difficulty_level` | int 1-5 | IRT-calibrated difficulty band |
| `structural_difficulty` | float | Continuous difficulty in [0, 1] |
| `is_sentinel` | bool | Contamination canary flag (5% of items) |
| `input` | object | `instruction`, `domain`, `examples`, `test_cases`, `confidence_prompt` |
| `expected` | object | `rule` (symbolic formula) and `answers` (list of valid strings) |
| `verification` | string | One of 8 rubric types |
| `perturbation` | object | `type`, `description`, `expected_answers` for robustness testing |
| `metadata` | object | `fingerprint`, `confound_tags`, `construct_tag`, `provenance`, `benchmark_version` |

### Pilot Calibration Results

| Metric | Value |
|---|---|
| Cronbach's alpha (internal consistency) | 0.994 |
| Mean point-biserial correlation | 0.559 |
| Items within effective difficulty range [10%, 90%] | 84% |
| Difficulty gradient validated (D1 easier than D5) | 3 out of 5 faculties |
| Observed D1 success rate | 89.7% |
| Observed D5 success rate | 15.7% |

---

## Evaluation Results (30 LLMs)

No model passed the CogNEx >= 0.50 threshold. The composite scores across 30 frontier models ranged from 0.165 to 0.318, representing less than two-thirds of the passing threshold.

### Full Leaderboard

| Rank | Model | CogNEx | L | E | A | M | S | CBI |
|---|---|---|---|---|---|---|---|---|
| 1 | GPT-5.4 | 0.318 | 0.006 | 0.592 | 0.754 | 0.655 | 0.393 | 0.008 |
| 2 | GPT-5.4 Mini | 0.299 | 0.010 | 0.563 | 0.646 | 0.525 | 0.385 | 0.015 |
| 3 | Gemini 2.5 Flash | 0.290 | 0.004 | 0.546 | 0.424 | 0.739 | 0.291 | 0.005 |
| 4 | GPT-OSS-20B | 0.289 | 0.051 | 0.580 | 0.632 | 0.402 | 0.320 | 0.081 |
| 5 | GPT-OSS-120B | 0.283 | 0.052 | 0.514 | 0.613 | 0.501 | 0.223 | 0.084 |
| 30 | DeepSeek-R1 | 0.165 | 0.003 | 0.214 | 0.342 | 0.215 | 0.091 | 0.009 |

### Faculty-Level Summary (30 Models)

| Faculty | Mean FIS | Passing Models (FIS >= 0.50) |
|---|---|---|
| Learning (L) | 0.007 | 0 / 30 |
| Executive (E) | 0.328 | 5 / 30 |
| Attention (A) | 0.383 | 11 / 30 |
| Metacognition (M) | 0.253 | 9 / 30 |
| Social Cognition (S) | 0.137 | 0 / 30 |

### Key Findings

**Learning failure is universal.** Mean Learning FIS across all 30 models was 0.007. No model could induce rules from genuinely novel symbol systems. This result holds regardless of model size, architecture, or provider, and represents the largest single gap between current LLMs and AGI-level cognitive performance.

**Cognitive imbalance is the norm.** Mean CBI was 0.016. Every model showed a spiked profile: relatively strong on Attention and Executive Function, near-zero on Learning and Social Cognition. The most extreme case was Gemini 2.5 Pro, which scored A = 0.743 alongside L = 0.000 and S = 0.000.

**Executive Function was the best discriminator.** Only Executive Function produced a meaningful gradient across all 30 models (FIS range: 0.032 to 0.592). Planning tasks (TF-E1) were the easiest sub-component; Task Switching (TF-E3) was challenging even for top models.

**Metacognition is model-dependent.** Nine models passed the Metacognition threshold, primarily on confidence calibration (TF-M1) and error detection (TF-M2). Strong Metacognition scores did not correlate with strong Social Cognition scores, indicating that self-monitoring capability does not transfer to social inference.

**Scale does not reliably predict cognitive generality.** DeepSeek-R1 (671B MoE parameters) scored 0.165. GPT-5.4 scored 0.318, nearly double, while Qwen 3 235B (0.239) was matched by Gemma 3 1B (0.233) on several faculty subscores. Architectural and training choices appear to matter more than parameter count for cognitive generalization tasks.

**Difficulty calibration was successful.** Observed success rates across difficulty bands: D1 = 89.7%, D2 = 76.7%, D3 = 54.0%, D4 = 25.3%, D5 = 15.7%. The intended gradient held in three of five faculties.

---

## Repository Structure

```
AGI Eval Framework/
|
|-- kaggle_notebook/
|   `-- cognex5_notebook.ipynb        # Self-contained Kaggle Benchmark notebook (49 cells)
|
|-- kaggle_dataset/
|   |-- fam_l_items.jsonl             # Learning faculty (300 items)
|   |-- fam_e_items.jsonl             # Executive Function faculty (300 items)
|   |-- fam_a_items.jsonl             # Attention faculty (300 items)
|   |-- fam_m_items.jsonl             # Metacognition faculty (300 items)
|   |-- fam_s_items.jsonl             # Social Cognition faculty (300 items)
|   |-- calibration_report.json       # Pilot calibration report
|   `-- dataset-metadata.json
|
|-- src/
|   |-- generators/
|   |   |-- learning_generator.py
|   |   |-- executive_generator.py
|   |   |-- attention_generator.py
|   |   |-- metacognition_generator.py
|   |   `-- social_cognition_generator.py
|   |-- scoring/
|   |   |-- hcsa.py                   # Hierarchical Cognitive Scoring Architecture
|   |   `-- rubric_scorers.py         # 8 rubric type implementations
|   |-- analysis/
|   |   |-- psychometrics.py          # IRT calibration, difficulty curves, point-biserial
|   |   |-- visualizations.py         # CogPrint radar, heatmaps, leaderboard strip
|   |   `-- model_simulator.py        # Reference model simulation for calibration
|   `-- pilot_calibration/
|       `-- calibration_runner.py
|
|-- kaggle_package/                   # Packaged submission for Kaggle upload
|-- kaggle_output/                    # Per-model evaluation outputs
|-- kaggle_output_benchmark/          # Full benchmark run outputs
|-- analysis_output/                  # Discrimination reports and figures
|-- figures_publication/              # Publication-quality figures (PDF, PNG, SVG)
|
|-- run_cognex5.py                    # Entry point: run full evaluation
|-- run_discrimination_analysis.py    # Entry point: psychometric analysis
|-- cognex5_leaderboard.py            # Leaderboard generation
|-- cognex5_comparison_dashboard.py   # Multi-model comparison dashboard
|-- cognex-5-benchmark.ipynb          # Development notebook
|
|-- COGNEX-5_Framework_Specification.md  # Full design specification
|-- COGNEX-5_Summary.md                  # Summary of framework and results
|-- COGNEX-5_Writeup.md                  # Kaggle competition writeup
|-- COGNEX-5_Extended_Results.pdf        # Full 30-model evaluation report
|-- COGNEX-5_Extended_Results.tex        # LaTeX source for the report
`-- README.md
```

---

## Quick Start

### Running an Evaluation on Kaggle

1. Navigate to [kaggle.com/benchmarks/tasks/new](https://www.kaggle.com/benchmarks/tasks/new).
2. Upload `kaggle_notebook/cognex5_notebook.ipynb` as a Benchmark Task notebook.
3. Attach the COGNEX-5 Evaluation Dataset as the input data source.
4. Run all cells. The notebook writes its own source code to the kernel filesystem (cells 1-18), loads the dataset (cell 19), runs the full evaluation (cells 20-38), and produces the complete scorecard and diagnostic figures (cells 39-47).
5. The notebook outputs a CogPrint radar chart, per-faculty heatmaps, a difficulty curve, and a leaderboard scorecard for each evaluated model.

### Running Locally

```bash
# Clone the repository
git clone https://github.com/tiamole/AGI-Eval-Framework.git
cd AGI-Eval-Framework

# Install dependencies
pip install -r kaggle_package/requirements.txt

# Run the full evaluation pipeline
python run_cognex5.py

# Run psychometric analysis
python run_discrimination_analysis.py
```

---

## Notebook Architecture

The self-contained Kaggle notebook is structured as follows:

| Cell Range | Purpose |
|---|---|
| 1-18 | Write all source code (generators, scoring, analysis) to the kernel filesystem |
| 19 | Load the dataset from the attached Kaggle input path |
| 20-38 | Run evaluation: item prompting, response parsing, HCSA scoring |
| 39-47 | Generate diagnostics: CogPrint, heatmaps, leaderboard scorecard, difficulty curves |
| 48-49 | Output final CogNEx score and pass/fail status |

The notebook is fully self-contained. No internet access or external code imports are required.

---

## Technical Details

### Anti-Contamination Mechanisms

Three independent mechanisms protect against training-data contamination.

First, all items use novel symbol systems and randomized domains. There is no correspondence between item surface features and any standard benchmark format or commonly seen training example.

Second, 5% of items are sentinel items. Each sentinel carries a unique answer fingerprint. Anomalously high accuracy on sentinels flags potential data leakage.

Third, every item has a perturbation variant (PertGen), a surface-level reformulation that preserves the cognitive demand but changes identifying details. Robustness is scored as the ratio of performance on perturbed items to performance on original items.

### IRT Calibration

A three-parameter logistic model is fit per item, estimating discrimination (a), location (b), and guessing (c) parameters. Items are flagged if a < 0.5 (poor discrimination) or c > 0.3 (high guessing floor). The D-factor scaling formula a = r_pb * 1.7 converts point-biserial correlations to the logistic IRT metric. Pilot calibration used 9 anchor items across 3 reference models.

### Rubric Types

| Rubric | Applied To |
|---|---|
| EXACT | Rule induction, belief revision, sequence tasks |
| PATTERN_MATCH | Symbol system outputs with valid equivalents |
| CONSTRAINT_CHECK | Planning and allocation tasks |
| CALIBRATION_CURVE | Confidence calibration (Expected Calibration Error) |
| THEORY_OF_MIND | False-belief and perspective-taking tasks |
| PRAGMATIC_INFERENCE | Sarcasm, implicature, indirect request tasks |
| PROCESS_QUALITY | Multi-step reasoning with intermediate steps |
| SEQUENCE_MATCH | Ordered output tasks |

---

## Comparison with Existing Benchmarks

| Benchmark | Faculty Isolation | Integration Metrics | IRT Calibration | Contamination Resistance | Balance Scoring |
|---|---|---|---|---|---|
| MMLU / MMLU-Pro | No | No | No | No | No |
| BIG-Bench | Partial | No | Post-hoc | No | No |
| ARC | No | No | No | No | No |
| GSM8K | No | No | No | No | No |
| HellaSwag | No | No | No | No | No |
| AgentBench | No | No | No | No | No |
| **COGNEX-5** | **Yes (5 faculties)** | **Yes** | **Yes (by design)** | **Yes (3 mechanisms)** | **Yes (CBI)** |

---

## Extended Results

`COGNEX-5_Extended_Results.pdf` contains the full 30-model evaluation report, including the complete leaderboard, per-faculty CogPrint profiles for each model, difficulty calibration curves, discrimination scatter plots, psychometric validation tables, and a detailed analysis of the cognitive gaps separating current frontier LLMs from the passing threshold.

---

## References

McBride, D. M., Cutting, J. C., and Zimmerman, C. (2022). *Cognitive Psychology: Theory, Process, and Methodology* (3rd ed.). SAGE.

Eysenck, M. W., and Keane, M. T. (2010). *Cognitive Psychology: A Student's Handbook* (6th ed.). Psychology Press.

Chollet, F. (2019). On the Measure of Intelligence. *arXiv preprint arXiv:1911.01547*.

Srivastava, A., et al. (2023). Beyond the Imitation Game: Quantifying and Extrapolating the Capabilities of Language Models. *Transactions on Machine Learning Research*.

---

## Citation

```bibtex
@misc{feyijimi2026cognex5,
  title        = {COGNEX-5: Cognitive Orchestra for General Intelligence Nexus Evaluation across Five Faculties},
  author       = {Feyijimi, Taiwo},
  year         = {2026},
  institution  = {University of Georgia},
  note         = {Kaggle x Google DeepMind: Measuring Progress Toward AGI (Cognitive Abilities) hackathon submission},
  url          = {https://github.com/tiamole/AGI-Eval-Framework}
}
```

---

## License

This project is licensed under the Creative Commons Attribution 4.0 International License (CC-BY-4.0). You are free to share and adapt the material for any purpose, provided appropriate credit is given.

