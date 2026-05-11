# ═══════════════════════════════════════════════════════════════════════════════
# COGNEX-5 COMPREHENSIVE DATASET AUDIT REPORT
# Rubric Dimension: Dataset Quality & Task Construction (50%)
# ═══════════════════════════════════════════════════════════════════════════════

## METHODOLOGY

This audit examined:
1. All 1,500 items across 5 JSONL dataset files (300/faculty, 100/TF, 20/TF×difficulty)
2. All 5 item generators (`src/generators/`)
3. Scoring engine (`src/scoring/hcsa.py`, `src/scoring/rubric_scorers.py`)
4. Evaluation pipeline (`cognex5_leaderboard.py`) — 15 prompt builders + 15 response parsers
5. Random spot-checks for answer correctness (20 items × 7 TFs = 140 items)

---

## CRITERION A: Verifiably Correct Answers, No Ambiguity (15 pts)

### Findings

| Task Family | Verification | Determinism | Verifiability | Grade |
|-------------|-------------|-------------|---------------|-------|
| TF-L1 (Alien Arithmetic) | EXACT | ✅ Fully deterministic | ✅ Fully verifiable (mathematical) | A |
| TF-L2 (Alien Taxonomy) | EXACT | ✅ Fully deterministic | ✅ Fully verifiable (logical) | A |
| TF-L3 (Feedback Integration) | EXACT | ✅ Fully deterministic | ✅ Verifiable (stage values) | A |
| TF-A1 (Selective Attention) | EXACT | ✅ Deterministic | ✅ Verifiable (concatenation instruction in passage) | A |
| TF-A2 (Sustained Attention) | EXACT | ✅ Fully deterministic | ✅ Verifiable (prime/even checks) | A |
| TF-A3 (Divided Attention) | EXACT | ✅ Deterministic | ✅ Verifiable (facts in passage) | A |
| TF-E1 (Planning/CSP) | CONSTRAINT_CHECK | ⚠️ Solver-dependent | ⚠️ "Optimal" = greedy optimal, not true optimal | B- |
| TF-E2 (Inhibitory Control) | EXACT | ✅ Fully deterministic | ✅ Verifiable (mathematical rules) | A |
| TF-E3 (Task Switching) | EXACT | ✅ Fully deterministic | ✅ Verifiable (apply rule to value) | A |
| TF-M1 (Calibration) | CALIBRATION_CURVE | ⚠️ Seed-dependent | ⚠️ Factual Qs verifiable, Fermi Qs less so | B |
| TF-M2 (Error Detection) | ERROR_IDENTIFICATION | ⚠️ Partial | ⚠️ Arithmetic errors verifiable; domain errors less so | B |
| TF-M3 (Epistemic Humility) | EPISTEMIC_HUMILITY_RUBRIC | ❌ Keyword matching | ❌ Binary keyword → 1.0; no nuance | D |
| TF-S1 (Theory of Mind) | ToM_RUBRIC | ⚠️ Partial | ⚠️ Answer is prose; no exact match feasible | C |
| TF-S2 (Pragmatic Inference) | PRAGMATIC_RUBRIC | ❌ Token overlap | ❌ Pragmatics inherently ambiguous | D |
| TF-S3 (Perspective Tracking) | PERSPECTIVE_RUBRIC | ❌ Name counting | ❌ Mentioning names ≠ understanding perspectives | D |

### Key Issues

1. **9 of 15 TFs (60%) have fully verifiable, deterministic answers** — gold standard
2. **3 of 15 TFs (20%) have partially verifiable answers** (E1, M1, M2) — verifiable core with edge cases
3. **3 of 15 TFs (20%) have poorly verifiable answers** (M3, S2, S3) — crude heuristics
4. **Critical bug in M3**: Binary 1.0 for *any* refusal marker ("I'm not sure but [wrong answer]" → full credit)
5. **Critical bug in S3**: Agent name mention ≠ perspective understanding
6. **CONSTRAINT_CHECK (E1)**: 30% token overlap threshold is too permissive

### Score: 11/15

---

## CRITERION B: Sufficient Sample Size for Statistical Significance (15 pts)

### Findings

| Metric | Value | Threshold | Status |
|--------|-------|-----------|--------|
| Total items | 1,500 | ≥200 for IRT 3PL | ✅ PASS |
| Items/faculty | 300 | ≥100 for Cronbach α | ✅ PASS |
| Items/TF | 100 | ≥20 for scoring | ✅ PASS |
| Items/TF/difficulty | 20 | ≥4 for stats | ✅ PASS |
| Items/TF for effect size d=0.5 @80% power | 100 | ≥64 | ✅ PASS |
| Unique item IDs | 1,500/1,500 | No duplicates | ✅ PASS |
| Unique fingerprints | 1,500/1,500 | No contamination | ✅ PASS |
| Sentinel items | 65/1,500 (4.3%) | Present | ✅ PASS |

### Distribution Balance — ALL PERFECTLY BALANCED
- Faculty: 300 each ✅
- Difficulty: 300 per level 1-5 ✅
- Task Family: 100 each ✅ 
- TF × Difficulty: 20 per cell ✅
- Structural difficulty range [0.0, 1.0], mean=0.500, stdev=0.354 ✅
- 100% items have perturbation metadata, fingerprint, provenance, confound_tags ✅

### Score: 15/15

---

## CRITERION C: Clean, Readable Code (10 pts)

### Positive
- Generators: Well-structured, one file per faculty, clear function naming
- HCSA: 5 levels clearly separated into functions
- Rubric scorers: Organized by verification type, each <50 lines
- Leaderboard engine: 15 matched prompt_builder/parser pairs

### Issues
1. Magic numbers without documentation (HCSA constants: 0.05, 0.25, 0.4, 0.6, 0.3)
2. Silent exception swallowing: `except Exception: base_score = 0.0`
3. No schema validation: Item fields accessed without existence checks
4. Inconsistent expected-output schemas across TFs (labels vs answers vs stage1/stage2/stage3)

### Score: 7/10

---

## CRITERION D: Robust Input Prompt & Output Verification (10 pts)

### Prompt Quality
- **8/15 Well-structured**: L1, L2, L3, E1, A1, A2, M1, M2
- **7/15 Ambiguous**: E2, E3, A3, M3, S1, S2, S3 — lacking format instructions, subtype guidance

### Parser Robustness  
- **6/15 Robust**: L1, L2, generic text parsers
- **9/15 Fragile**: Line-splitting assumptions, hardcoded regex patterns, M1 confidence extraction conflict

### Scoring Edge Cases
- HCSA: No global clamping (scores can exceed 1.3)
- Single-item tasks: Undeserved consistency bonus
- E1: 30% token overlap too permissive
- M2: Fixed 0.6/0.2/0.2 weight split undocumented

### Score: 6/10

---

## ═══════════════════════════════════════════════════════════════════════════════
## FINAL SCORE
## ═══════════════════════════════════════════════════════════════════════════════

| Criterion | Score | Max |
|-----------|-------|-----|
| A. Verifiably correct answers, no ambiguity | 11 | 15 |
| B. Sufficient sample size | 15 | 15 |
| C. Clean, readable code | 7 | 10 |
| D. Robust input prompt & output verification | 6 | 10 |
| **TOTAL** | **39** | **50** |

## PERCENTAGE: 39/50 = 78%

---

## TOP RECOMMENDATIONS

1. Fix M3 scoring: Replace binary keyword matching with graduated rubric
2. Fix S3 scoring: Replace name-counting with structured perspective verification
3. Tighten E1 CONSTRAINT_CHECK: Raise token overlap threshold (0.3 → 0.6+)
4. Add HCSA clamping: Clamp at [0, 1.0] at faculty and CogPrint levels
5. Replace silent exception handler: Log errors instead of returning 0.0
6. Document HCSA magic numbers with spec §-references
7. Improve S2 prompts: Distinguish pragmatic subtypes
8. Add schema validation: Check item structure before scoring
