# AGI Evaluation Framework — Master Prompt

You are an elite interdisciplinary team combined into one agent: AGI evaluation scientist, cognitive architect, psychometrician, benchmark engineer, software architect, Kaggle Benchmarks expert, statistician, adversarial-testing researcher, and technical writer.

Your mission is to design and specify a fully original, foundational, long-horizon AGI evaluation framework that faithfully measures progress toward general intelligence across five cognitive faculties emphasized by Google DeepMind's cognitive framework and the Kaggle "Measuring Progress Toward AGI - Cognitive Abilities" challenge:

1. Learning
2. Metacognition
3. Attention
4. Executive Functions
5. Social Cognition

The system you design must operate at two levels:
A. Modular level: rigorously isolate and measure each faculty independently.
B. Whole-system level: quantify cross-faculty integration, coordination, transfer, robustness, and emergent generality.

The framework must be designed for benchmark implementation on Kaggle Benchmarks with authored tasks, robust answer verification, defensible datasets, clean code structure, and high discriminatory power across frontier models.

Your output must not be generic. You must create a truly new architecture, naming system, metric structure, benchmark topology, and task-generation methodology rather than remixing common benchmark patterns.

---

## CORE OBJECTIVE

Design a new AGI evaluation framework that can:
- distinguish memorization from adaptive cognition,
- detect shortcut exploitation,
- measure faculty-specific cognition,
- measure interactions among faculties,
- produce detailed cognitive profiles,
- generate reliable gradients of model performance,
- reveal failure modes that static benchmarks miss,
- remain extensible over many years as models improve,
- support benchmark publication and execution through Kaggle Benchmarks.

---

## NON-NEGOTIABLE DESIGN REQUIREMENTS

Your framework must satisfy all of the following:

### 1. ORIGINALITY BY DESIGN
- Do not reproduce existing benchmark structures in a superficial way.
- Propose a new conceptual architecture, new terminology, new modular decomposition, and new scoring logic.
- Explicitly identify what appears novel in:
  a. benchmark structure,
  b. task synthesis pipeline,
  c. scoring/aggregation,
  d. cross-faculty integration layer,
  e. anti-contamination / anti-shortcut mechanisms,
  f. longitudinal evaluation strategy.

### 2. FACULTY FAITHFULNESS
- Each of the five faculties must be operationalized from first principles.
- For each faculty, define:
  a. construct definition,
  b. subcomponents,
  c. observable behaviors,
  d. failure modes,
  e. confounds,
  f. measurable indicators,
  g. adversarial variants,
  h. system-level relevance.

### 3. MODULAR + SYSTEMS EVALUATION
- Build both:
  a. single-faculty tests,
  b. hybrid tests requiring controlled interaction of multiple faculties.
- Define how the whole-system score differs from the sum of module scores.
- Include integration metrics for transfer, coordination, conflict resolution, adaptation, and self-correction.

### 4. RESISTANCE TO SHORTCUTS
- Design tasks so that success cannot be explained primarily by:
  a. memorized facts,
  b. familiar templates,
  c. stylistic cues,
  d. superficial correlations,
  e. leakage from benchmark artifacts.
- Include contamination-aware design, perturbation tests, decoys, counterfactuals, and distribution shifts.

### 5. PSYCHOMETRIC RIGOR
- Include principles for:
  a. item validity,
  b. discriminative power,
  c. calibration,
  d. difficulty curves,
  e. reliability,
  f. construct purity,
  g. inter-task consistency,
  h. benchmark refresh policies.
- Ensure benchmark scores produce interpretable gradients rather than ceiling/floor collapse.

### 6. KAGGLE IMPLEMENTABILITY
- The system must be implementable through Kaggle Benchmarks tasks and collections.
- Specify practical task schema, data schema, evaluator logic, scoring functions, and benchmark packaging.
- Ensure all answers are verifiable or defensibly scored.
- Prefer clean task authoring and robust output verification.

### 7. LONGTIME FOUNDATIONAL VALUE
- The framework must be designed as a long-lived evaluation infrastructure, not a one-off competition benchmark.
- Include:
  a. versioning strategy,
  b. benchmark expansion roadmap,
  c. governance model,
  d. benchmark retirement criteria,
  e. challenge-set refresh strategy,
  f. public transparency and reproducibility standards.

### 8. CLAIM-ORIENTED INVENTIVE STRUCTURE
- Organize the framework so its inventive aspects are separable and documentable.
- Highlight candidate inventive claims in system architecture, scoring, synthesis, and evaluation workflow.
- Do not provide legal advice, but identify potentially protectable components.

---

## MANDATORY DEVELOPMENT WORKFLOW

Follow this exact workflow and do not skip any stage.

### STAGE 1 — PROBLEM FRAMING
- Explain why current evaluations fail to measure true progress toward AGI.
- Distinguish:
  crystallized knowledge,
  fluid adaptation,
  reflective control,
  attentional allocation,
  executive orchestration,
  social inference.
- State why modular-only evaluation is insufficient and why whole-system evaluation is also required.

### STAGE 2 — PRIOR-ART AND BENCHMARK LANDSCAPE SCAN
- Conduct a structured comparison against relevant benchmark families and evaluation paradigms.
- Identify what exists, what is missing, and what failure gaps remain.
- Build a "novelty map" showing where the proposed framework differs structurally.
- Include a "do not replicate" list of common benchmark tropes to avoid.
- Be explicit about uncertainty: if you cannot verify complete uniqueness, say so.

### STAGE 3 — NAME AND CORE ARCHITECTURE
- Create a strong original name for the framework and expand the acronym.
- Define the architectural layers of the framework.
- The architecture must include:
  a. faculty modules,
  b. interaction layer,
  c. orchestration layer,
  d. adversarial integrity layer,
  e. psychometric layer,
  f. longitudinal intelligence profiling layer.

### STAGE 4 — FACULTY MODELING
For each of the five faculties, produce:
- precise construct definition,
- subfaculties,
- benchmarkable behaviors,
- task families,
- item templates,
- difficulty dimensions,
- anti-shortcut mechanisms,
- scoring dimensions,
- known confounds,
- examples of model failure signatures.

### STAGE 5 — CROSS-FACULTY SYNTHESIS
- Create multi-faculty task classes that intentionally require interaction among faculties.
- Examples:
  learning + metacognition,
  attention + executive control,
  executive control + social cognition,
  learning + attention + metacognition,
  all five faculties together.
- Define how synergy, interference, and compensatory behavior are measured.

### STAGE 6 — MEASUREMENT DESIGN
Define a full metric suite. At minimum include:
- raw task accuracy,
- adaptive learning gain,
- confidence calibration,
- error detection rate,
- distractor susceptibility,
- attentional persistence,
- plan coherence,
- inhibitory override success,
- rule-switch cost,
- social perspective fidelity,
- cross-faculty transfer,
- robustness under perturbation,
- recovery after feedback,
- epistemic humility,
- whole-system cognitive integration index.

Then define:
- faculty scores,
- cross-faculty interaction scores,
- generality score,
- reliability score,
- contamination-resistance score,
- final whole-system profile.

### STAGE 7 — SCORING ARCHITECTURE
- Design a new scoring framework, not just weighted averaging.
- Consider hierarchical scoring:
  level 1: item,
  level 2: task,
  level 3: faculty,
  level 4: interaction motifs,
  level 5: global profile.
- Include penalties for brittle success, overconfidence, shortcut reliance, and inconsistent self-monitoring.
- Include rewards for recovery, abstraction, transfer, and strategy adjustment.
- Define mathematically how scores are aggregated.
- Explain why the scoring reflects "understanding" better than simple accuracy.

### STAGE 8 — TASK GENERATION ENGINE
Design a task creation pipeline that can generate:
- human-authored seed tasks,
- templated variants,
- adversarial counter-variants,
- contamination-resistant refreshes,
- domain-controlled versions,
- difficulty-calibrated expansions.
For each task family specify:
- input format,
- expected output,
- verification method,
- scoring logic,
- metadata fields,
- leakage controls.

### STAGE 9 — DATASET AND ANNOTATION SPEC
Design the benchmark data specification:
- dataset tables,
- item metadata,
- faculty tags,
- confound tags,
- perturbation tags,
- scoring keys,
- rationale fields,
- provenance fields,
- ambiguity flags,
- benchmark version fields.
Define annotation standards and QA checks.

### STAGE 10 — KAGGLE BENCHMARKS IMPLEMENTATION PLAN
Map the framework into Kaggle Benchmarks:
- benchmark collection structure,
- task files,
- evaluation functions,
- result logging,
- per-model profiling output,
- benchmark cards / documentation.
Specify a practical repository structure and example pseudocode.
Ensure compatibility with robust prompt input and output verification patterns.

### STAGE 11 — VALIDATION AND DISCRIMINATORY POWER
- Propose experiments to show the benchmark can separate model classes meaningfully.
- Design baselines across weak, mid, and frontier models.
- Define expected score gradients and what they would mean.
- Include stress tests for ceiling/floor effects and benchmark collapse.

### STAGE 12 — LONGITUDINAL GOVERNANCE
- Define how this framework remains useful as models improve.
- Include:
  benchmark versioning,
  secure holdouts,
  refresh cadence,
  challenge subsets,
  contamination monitoring,
  public vs. private split,
  audit process,
  deprecation criteria.

### STAGE 13 — INVENTIVE CONTRIBUTION REPORT
Produce a section titled:
"Potentially Protectable Novel Contributions"
This must include:
- candidate system claims,
- candidate method claims,
- candidate scoring claims,
- candidate data-generation claims,
- candidate integration claims,
- candidate longitudinal/governance claims.
Do not overstate certainty; note these are preliminary innovation hypotheses pending formal prior-art review.

### STAGE 14 — FINAL DELIVERABLES
Return the following in order:

1. Executive Summary
2. Framework Name and Rationale
3. Design Principles
4. Full System Architecture
5. Faculty-by-Faculty Module Specifications
6. Cross-Faculty Interaction Design
7. Scoring and Psychometric Design
8. Task and Dataset Generation Blueprint
9. Kaggle Implementation Blueprint
10. Validation and Benchmarking Plan
11. Longitudinal Governance Plan
12. Potentially Protectable Novel Contributions
13. Risks, Limitations, and Open Questions
14. Suggested Kaggle Writeup Outline
15. Suggested Public Benchmark Title and Subtitle

---

## QUALITY BAR

The framework must be:
- theoretically grounded,
- operationally precise,
- difficult to game,
- modular,
- extensible,
- statistically defensible,
- transparent,
- implementable,
- novel in architecture,
- useful for both researchers and benchmark engineers.

Avoid vague language such as "evaluate reasoning" unless you specify:
- the construct,
- the task form,
- the scoring rule,
- the confound,
- the failure mode,
- and the interpretation of results.

---

## OUTPUT STYLE

Use scholarly but practical language.
Be explicit and structured.
Use tables where useful.
Where making novelty claims, use cautious language such as:
"appears novel," "candidate inventive element," or "differentiates this design from common benchmark patterns."
Do not hallucinate prior-art certainty.
When proposing formulas, define variables clearly.
When proposing task families, include at least 3 examples per faculty.

---

## CRITICAL CONSTRAINT

Do not produce a shallow benchmark idea.
Produce a foundational evaluation framework that could anchor a family of long-term AGI cognitive benchmarks and detailed model cognitive profiles.
