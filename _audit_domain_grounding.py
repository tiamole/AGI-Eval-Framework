"""Analyze whether COGNEX-5 dataset items are domain-grounded.

Domain-grounded = tasks reference real-world domains, factual content,
or meaningful contexts (vs purely abstract/synthetic stimuli).
"""
import json, collections, re, random
from pathlib import Path

DATA_DIR = Path("kaggle_dataset")
all_items = []
for f in sorted(DATA_DIR.glob("fam_*_items.jsonl")):
    with open(f, encoding="utf-8") as fh:
        for line in fh:
            all_items.append(json.loads(line))

random.seed(42)

# ── Helper: extract textual content from item ────────────────────────
def get_text(item):
    """Return concatenated text from input and expected for analysis."""
    parts = []
    inp = item.get("input", {})
    if isinstance(inp, dict):
        for k, v in inp.items():
            if isinstance(v, str):
                parts.append(v)
            elif isinstance(v, list):
                for el in v:
                    if isinstance(el, str):
                        parts.append(el)
                    elif isinstance(el, dict):
                        parts.extend(str(vv) for vv in el.values() if isinstance(vv, str))
            elif isinstance(v, dict):
                parts.extend(str(vv) for vv in v.values() if isinstance(vv, str))
    return " ".join(parts)

# ── Real-world domain indicators ─────────────────────────────────────
DOMAIN_INDICATORS = {
    "science": re.compile(r"\b(photosynthesis|molecule|chemical|physics|biology|ecosystem|cell|DNA|RNA|atom|gravity|thermodynamic|quantum|evolution|species|genome|protein|enzyme|specimen|biomarker|reagent|compound|tensile|alloy|polymer|crystalline)\b", re.I),
    "medicine": re.compile(r"\b(patient|diagnosis|treatment|symptom|disease|clinical|hospital|drug|therapy|medical|surgeon|infection|antibiotic|vaccine|prescription|dosimetry|dosage|pharmaceutical|veterinary|triage|nurse|ward|chart|intake|discharge)\b", re.I),
    "geography": re.compile(r"\b(population|country|capital|region|province|territory|continent|ocean|latitude|longitude|geography|city|climate|border)\b", re.I),
    "history": re.compile(r"\b(century|historical|ancient|medieval|civilization|empire|dynasty|revolution|colonization|independence|monarch|treaty|war\b|battle|conquest)\b", re.I),
    "math_real": re.compile(r"\b(percentage|inflation|salary|budget|profit|revenue|cost|interest rate|stock|market|investment|mortgage|loan|tax|GDP)\b", re.I),
    "technology": re.compile(r"\b(algorithm|software|hardware|programming|database|internet|server|network|cybersecurity|encryption|API|cloud computing|AI|machine learning)\b", re.I),
    "social": re.compile(r"\b(workplace|team|colleague|meeting|negotiation|interview|manager|employee|supervisor|hire|resign|promotion|feedback|customer|mediator|interpersonal|consultant|reviewer|analyst|operator|routing)\b", re.I),
    "education": re.compile(r"\b(student|teacher|curriculum|exam|lecture|school|university|professor|assignment|graduate|classroom|instructor|manuscript|peer review)\b", re.I),
    "environment": re.compile(r"\b(pollution|sustainability|renewable|carbon|deforestation|conservation|biodiversity|emission|recycling|habitat|environmental|monitoring station|air quality|sensor)\b", re.I),
    "psychology": re.compile(r"\b(cognitive|emotion|anxiety|behavior|memory|attention|perception|bias|motivation|stress|personality|mental health)\b", re.I),
    "law": re.compile(r"\b(court|legal|statute|contract|liability|regulation|judge|attorney|plaintiff|defendant|verdict|legislation|policy analyst|briefing|evidence)\b", re.I),
    "engineering": re.compile(r"\b(bridge|structural|load|capacity|pressure|velocity|torque|circuit|voltage|calibration|temperature|degrees|measurement|factory|warehouse|assembly line|quality control|inspection|shipment|logistics)\b", re.I),
    "professional_applied": re.compile(r"\b(laboratory|lab\b|forensic|agricultural|yield|harvest|materials science|geological|survey|botanical|food safety|accountant|biostatistician|air traffic|packet|security analyst|protocol|sample|specimen|ticket|routing|triage|filing cabinet|supply closet|staff locker|reception)\b", re.I),
}

# ── Fictional/synthetic indicators ────────────────────────────────────
SYNTHETIC_INDICATORS = {
    "alien_language": re.compile(r"\b(⊛|⊕|⟡|⊘|⊞|Graxoid|Waho|Pife|Vani|Rabe|Juno|alien|invented|creature|species_name)\b", re.I),
    "fictional_names": re.compile(r"\b(Bize|Bixeja|Qinisa|Yijeya|Gazi|Xeneq|Biwud|Zethara|Nauru|Korvath|Brannigan)\b", re.I),
    "made_up_numbers": re.compile(r"\b(code|concatenated with|pilot study|no longer valid)\b", re.I),
    "abstract_symbols": re.compile(r"[⊛⊕⟡⊘⊞△▽◇◈]"),
}

# ── Analysis per Task Family ──────────────────────────────────────────
tf_counts = collections.Counter(it["task_family"] for it in all_items)

print("=" * 80)
print("COGNEX-5 DOMAIN-GROUNDING ANALYSIS")
print("=" * 80)

tf_results = {}
for tf in sorted(tf_counts.keys()):
    tf_items = [it for it in all_items if it["task_family"] == tf]
    fac = tf_items[0]["faculty"]
    
    domain_hits = collections.Counter()
    synthetic_hits = collections.Counter()
    domain_items = 0
    synthetic_items = 0
    grounded_items = 0
    
    for it in tf_items:
        text = get_text(it)
        item_has_domain = False
        item_has_synthetic = False
        
        for dname, pat in DOMAIN_INDICATORS.items():
            matches = pat.findall(text)
            if matches:
                domain_hits[dname] += len(matches)
                item_has_domain = True
        
        for sname, pat in SYNTHETIC_INDICATORS.items():
            matches = pat.findall(text)
            if matches:
                synthetic_hits[sname] += len(matches)
                item_has_synthetic = True
        
        if item_has_domain:
            domain_items += 1
        if item_has_synthetic:
            synthetic_items += 1
        if item_has_domain and not item_has_synthetic:
            grounded_items += 1
    
    # Classify
    domain_pct = domain_items / len(tf_items) * 100
    synthetic_pct = synthetic_items / len(tf_items) * 100
    grounded_pct = grounded_items / len(tf_items) * 100
    
    if grounded_pct >= 70:
        grounding = "DOMAIN-GROUNDED"
    elif domain_pct >= 50:
        grounding = "MIXED (domain + synthetic)"
    elif synthetic_pct >= 70:
        grounding = "SYNTHETIC/ABSTRACT"
    else:
        grounding = "MINIMAL GROUNDING"
    
    tf_results[tf] = {
        "faculty": fac,
        "grounding": grounding,
        "domain_pct": domain_pct,
        "synthetic_pct": synthetic_pct,
        "grounded_pct": grounded_pct,
        "top_domains": domain_hits.most_common(3),
        "top_synthetic": synthetic_hits.most_common(3),
    }

# ── Print results ────────────────────────────────────────────────────
for tf in sorted(tf_results.keys()):
    r = tf_results[tf]
    print(f"\n{'─' * 70}")
    print(f"  {tf} ({r['faculty']})")
    print(f"  Classification: {r['grounding']}")
    print(f"  Items w/ domain references: {r['domain_pct']:.0f}%")
    print(f"  Items w/ synthetic markers: {r['synthetic_pct']:.0f}%")
    print(f"  Purely domain-grounded:     {r['grounded_pct']:.0f}%")
    if r["top_domains"]:
        top_d = ", ".join(f"{d}({n})" for d, n in r["top_domains"])
        print(f"  Top domains: {top_d}")
    if r["top_synthetic"]:
        top_s = ", ".join(f"{s}({n})" for s, n in r["top_synthetic"])
        print(f"  Top synthetic: {top_s}")

# ── Detailed sample inspection (3 per TF) ────────────────────────────
print(f"\n\n{'=' * 80}")
print("SAMPLE INSPECTION (3 items per TF)")
print("=" * 80)

for tf in sorted(tf_counts.keys()):
    tf_items = [it for it in all_items if it["task_family"] == tf]
    samples = random.sample(tf_items, min(3, len(tf_items)))
    print(f"\n[{tf}] {tf_items[0]['faculty']}")
    for s in samples:
        text = get_text(s)
        # Truncate for readability
        snippet = text[:300].replace("\n", " ").strip()
        print(f"  {s['item_id']} D{s['difficulty_level']}: {snippet}...")

# ── Overall summary ──────────────────────────────────────────────────
print(f"\n\n{'=' * 80}")
print("OVERALL DOMAIN-GROUNDING SUMMARY")
print("=" * 80)

cats = collections.Counter(r["grounding"] for r in tf_results.values())
for cat, cnt in sorted(cats.items()):
    tfs = [tf for tf, r in tf_results.items() if r["grounding"] == cat]
    print(f"  {cat}: {cnt}/15 TFs — {', '.join(tfs)}")

# Faculty-level domain grounding
print(f"\n  Faculty-level domain coverage:")
for fac in sorted(set(r["faculty"] for r in tf_results.values())):
    fac_tfs = [tf for tf, r in tf_results.items() if r["faculty"] == fac]
    fac_domain_avg = sum(tf_results[tf]["domain_pct"] for tf in fac_tfs) / len(fac_tfs)
    fac_synthetic_avg = sum(tf_results[tf]["synthetic_pct"] for tf in fac_tfs) / len(fac_tfs)
    print(f"    {fac:22s}: domain={fac_domain_avg:.0f}%, synthetic={fac_synthetic_avg:.0f}%")

# Compute overall score
total_domain = sum(r["domain_pct"] for r in tf_results.values()) / 15
total_synthetic = sum(r["synthetic_pct"] for r in tf_results.values()) / 15
total_grounded = sum(r["grounded_pct"] for r in tf_results.values()) / 15
print(f"\n  OVERALL: domain_ref={total_domain:.0f}%, synthetic={total_synthetic:.0f}%, purely_grounded={total_grounded:.0f}%")

# Verdict
print(f"\n  VERDICT:", end=" ")
if total_grounded >= 60:
    print("Strongly domain-grounded benchmark")
elif total_domain >= 50:
    print("Mixed grounding — real-world domains with synthetic scaffolding")
elif total_domain >= 30:
    print("Partially domain-grounded — synthetic-heavy with domain references")
else:
    print("Primarily synthetic/abstract benchmark — limited domain grounding")
