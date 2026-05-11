# COGNEX-5: Cognitive Orchestra for General Intelligence

## Nexus Evaluation across Five Faculties

**Kaggle × Google DeepMind: Measuring Progress Toward AGI**

COGNEX-5 is an AGI evaluation benchmark that measures *how* AI models think, not just *what* they know. It tests five core cognitive faculties — **Learning & Generalisation**, **Executive Function**, **Attention & Working Memory**, **Metacognition & Self-Monitoring**, and **Social Cognition** — across 15 task families and 1,500 psychometrically calibrated items at five difficulty levels.

Unlike traditional benchmarks that reward pattern-matching to training data, COGNEX-5 uses novel, procedurally generated tasks that resist memorisation and require genuine cognitive processing. Each model receives a **CogPrint** — a multidimensional cognitive profile — and a **CogNEx composite score**, scored through a Hierarchical Cognitive Scoring Architecture (HCSA) grounded in IRT psychometrics.

### Key Features

- **Dual-resolution evaluation** — modular faculty-level tests + cross-faculty integration tasks
- **Difficulty-calibrated items** (D1–D5) with validated discrimination gradients
- **Cognitive Balance Index** — penalises models that ace one faculty but fail others
- **Publication-quality diagnostics** — radar charts, heatmaps, and per-task scorecards
- **Fully self-contained** Kaggle notebook — no external code uploads needed

### Five Cognitive Faculties

| Faculty | Code | Task Families | Items |
|---------|------|---------------|-------|
| Learning & Generalisation | L | TF-L1, L2, L3 | 300 |
| Executive Function | E | TF-E1, E2, E3 | 300 |
| Attention & Working Memory | A | TF-A1, A2, A3 | 300 |
| Metacognition & Self-Monitoring | M | TF-M1, M2, M3 | 300 |
| Social Cognition | S | TF-S1, S2, S3 | 300 |

### Scoring Architecture (HCSA)

The Hierarchical Cognitive Scoring Architecture aggregates across five levels:

1. **Item scores** — rubric-based scoring per item
2. **Task Family scores** — mean score within each of the 15 task families
3. **Faculty Intelligence Scores (FIS)** — weighted aggregation per faculty
4. **CogPrint** — the 5-dimensional cognitive profile
5. **CogNEx composite** — single scalar summary (0.0–1.0)

### Project Structure

```
├── kaggle_notebook/
│   └── cognex5_notebook.ipynb    # Self-contained Kaggle notebook (49 cells)
├── kaggle_dataset/
│   ├── fam_l_items.jsonl         # Learning faculty (300 items)
│   ├── fam_e_items.jsonl         # Executive function (300 items)
│   ├── fam_a_items.jsonl         # Attention (300 items)
│   ├── fam_m_items.jsonl         # Metacognition (300 items)
│   ├── fam_s_items.jsonl         # Social cognition (300 items)
│   └── calibration_report.json   # Pilot calibration report
├── src/
│   ├── generators/               # Procedural item generators (5 modules)
│   ├── scoring/                  # HCSA scoring + rubric scorers
│   ├── analysis/                 # Psychometrics, visualisations, model simulator
│   └── pilot_calibration/        # Calibration runner
├── COGNEX-5_Framework_Specification.md
└── AGI_Eval_Framework_Prompt.md
```

### Quick Start

1. Upload the notebook to Kaggle as a **Benchmark Task** notebook (via [kaggle.com/benchmarks/tasks/new](https://www.kaggle.com/benchmarks/tasks/new))
2. Attach the COGNEX-5 Evaluation Dataset as input data
3. Run all cells — the notebook writes its own source code, loads the dataset, evaluates the LLM, and produces the full scorecard + figures

### Extended Results

**COGNEX-5_Extended_Results.pdf** — Comprehensive 30-model evaluation across five cognitive faculties with full leaderboard, psychometric validation, faculty profiles, difficulty calibration, and diagnostic analysis of cognitive gaps in frontier LLMs.

### License

CC-BY-4.0
