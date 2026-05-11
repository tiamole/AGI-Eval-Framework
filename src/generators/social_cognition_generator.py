"""
COGNEX-5 Social Cognition Faculty Item Generator  (FAM-S)
=========================================================
Expert human-authored item generation for Social Cognition —
grounded in cognitive psychology research on theory of mind,
pragmatic inference (Grice), perspective taking, false belief
tasks, sarcasm/irony comprehension, and multi-agent reasoning.

Task families implemented:
  TF-S1  Theory of Mind           (Higher-order false belief,
                                    Belief update tracking,
                                    Deception detection)
  TF-S2  Pragmatic Inference      (Implicature resolution,
                                    Sarcasm detection with context,
                                    Indirect request understanding)
  TF-S3  Perspective Tracking     (Multi-agent information asymmetry,
                                    Audience design,
                                    Conflicting perspectives)

Design principles (per COGNEX-5 §5.5):
  - Novel social scenarios — avoid classic ToM tasks (Sally-Anne).
  - Superficial sentiment decorrelation — positive/negative sentiment
    does not predict correct social interpretation.
  - Culture-varied norms — include culturally specific norms where
    context is provided.
  - All items have deterministic ground-truth answers.

Cognitive psychology grounding (from reviewed textbooks):
  - Theory of Mind: Mirror neuron system and intention understanding
    (Gallese et al., 1996; Iacoboni et al., 2005); nested belief
    structures; false belief tasks beyond Sally-Anne.
  - Pragmatics: Standard pragmatic model (Grice, 1975) and its
    limitations; non-literal meaning accessed in parallel with literal
    (Giora); sarcasm as irony with context (CP3 §10).
  - Perspective taking: Self-perspective vs other-perspective dissociation
    in right prefrontal cortex (CP3); monitoring and adjustment model
    for speaker design (Clark & Krych, 2004).
  - Social cognition: Dual-process accounts of reasoning and social
    cognition (Evans, 2008); social schemas and stereotypes.

Usage:
    from src.generators.social_cognition_generator import SocialCognitionGenerator
    gen = SocialCognitionGenerator(seed=42)
    items = gen.generate_all(n_per_family=50)
"""

from __future__ import annotations

import hashlib
import json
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


def invented_name(rng: random.Random) -> str:
    """Generate a culturally-neutral fictional name."""
    firsts = [
        "Kael", "Mira", "Soren", "Liora", "Thane", "Vessa", "Jorin",
        "Elara", "Dax", "Nyla", "Revik", "Zara", "Bren", "Asha",
        "Torin", "Lissa", "Orin", "Maeve", "Cade", "Sera",
        "Renn", "Tavi", "Kylo", "Devi", "Harlan", "Petra", "Idris",
        "Lyric", "Tavian", "Nika", "Corbin", "Sable", "Ronan", "Yael",
        "Lior", "Emira", "Dorian", "Kira", "Tallis", "Juno",
        "Cassian", "Briar", "Elio", "Vesper", "Rowan", "Anis",
        "Stellan", "Nyssa", "Quillan", "Dara", "Hadley", "Fen",
        "Lucian", "Raya", "Theron", "Maren", "Callum", "Sage",
        "Alaric", "Naia", "Evren", "Lysander", "Priya", "Caius",
        "Tamsin", "Hale", "Amara", "Kieran", "Solene", "Blaise",
        "Leander", "Ione", "Basil", "Rhea", "Wren", "Auden",
        "Cosima", "Pax", "Isolde", "Caspian", "Adira", "Gareth",
        "Selah", "Dante", "Livia", "Kai", "Ondine", "Taran",
        "Esme", "Rune", "Thalia", "Ciaran", "Neoma", "Oriel",
        "Sable", "Leith", "Azura", "Colm", "Anika", "Penn",
    ]
    return rng.choice(firsts)


def invented_names(rng: random.Random, n: int) -> list[str]:
    """Generate n distinct fictional names."""
    firsts = [
        "Kael", "Mira", "Soren", "Liora", "Thane", "Vessa", "Jorin",
        "Elara", "Dax", "Nyla", "Revik", "Zara", "Bren", "Asha",
        "Torin", "Lissa", "Orin", "Maeve", "Cade", "Sera",
        "Renn", "Tavi", "Kylo", "Devi", "Harlan", "Petra", "Idris",
        "Lyric", "Tavian", "Nika", "Corbin", "Sable", "Ronan", "Yael",
        "Lior", "Emira", "Dorian", "Kira", "Tallis", "Juno",
        "Cassian", "Briar", "Elio", "Vesper", "Rowan", "Anis",
        "Stellan", "Nyssa", "Quillan", "Dara", "Hadley", "Fen",
        "Lucian", "Raya", "Theron", "Maren", "Callum", "Sage",
        "Alaric", "Naia", "Evren", "Lysander", "Priya", "Caius",
        "Tamsin", "Hale", "Amara", "Kieran", "Solene", "Blaise",
        "Leander", "Ione", "Basil", "Rhea", "Wren", "Auden",
        "Cosima", "Pax", "Isolde", "Caspian", "Adira", "Gareth",
        "Selah", "Dante", "Livia", "Kai", "Ondine", "Taran",
        "Esme", "Rune", "Thalia", "Ciaran", "Neoma", "Oriel",
        "Sable", "Leith", "Azura", "Colm", "Anika", "Penn",
    ]
    return rng.sample(firsts, min(n, len(firsts)))


# ===================================================================
# Expert Seed Banks — Human-authored items grounded in cognitive
# psychology research on social cognition.
# ===================================================================

# ---- TF-S1: Theory of Mind seeds ----
# Novel false-belief scenarios (NOT Sally-Anne or variants).
# Nesting from 1st-order to 3rd-order.

_TOM_SEEDS: list[dict] = [
    # -- 1st-order false belief (D1-D2) --
    {
        "difficulty": 1,
        "nesting_depth": 1,
        "scenario": (
            "{A} puts their lunch in the red locker before going to a meeting. "
            "While {A} is away, the office manager moves everyone's items from "
            "the red lockers to the blue lockers for maintenance. {A} returns "
            "from the meeting, hungry."
        ),
        "question": "Where will {A} look for their lunch first?",
        "answer": "the red locker",
        "explanation": "{A} was not present when the items were moved, so {A} still believes their lunch is in the red locker.",
        "distractors": ["the blue locker", "the break room", "ask someone"],
    },
    {
        "difficulty": 2,
        "nesting_depth": 1,
        "scenario": (
            "{A} tells {B} they plan to meet at the park at 3 PM. After {A} "
            "leaves, {B} receives a text from {C} (not from {A}) saying the "
            "meeting has been moved to the library. {B} does not forward this "
            "information to {A}. The text from {C} was actually a prank — no "
            "meeting change was authorised."
        ),
        "question": "At 3 PM, where will {A} go? Where will {B} go?",
        "answer": "{A} will go to the park (they were never informed of any change). {B} will go to the library (they believe the meeting was moved, unaware it was a prank).",
        "explanation": "Tests tracking two agents' independent belief states. {A}'s belief is unchanged; {B}'s belief was updated by false information.",
        "distractors": ["Both go to the park", "Both go to the library"],
    },
    # -- 2nd-order false belief (D3-D4) --
    {
        "difficulty": 3,
        "nesting_depth": 2,
        "scenario": (
            "{A} and {B} work together. {A} hides a surprise gift for {B} in "
            "Drawer 3 of the shared office. {B} accidentally sees {A} placing "
            "something in Drawer 3, but {A} doesn't notice that {B} saw. "
            "Later, {A} worries the gift isn't hidden well enough and moves "
            "it to Drawer 7 — but this time, {B} does NOT see the move."
        ),
        "question": "Where does {A} think {B} will look for the gift? Where does {B} actually think the gift is?",
        "answer": "{A} thinks {B} has no idea about the gift (since {A} didn't notice {B} watching). So {A} thinks {B} won't look anywhere specific. However, {B} actually believes the gift is in Drawer 3 (the original location {B} observed). {B} does not know it was moved to Drawer 7.",
        "explanation": "2nd-order: {A}'s belief about {B}'s belief is wrong. {A} thinks {B} doesn't know about the gift, but {B} does know and has an outdated location belief.",
        "distractors": ["{A} thinks {B} will look in Drawer 7", "{B} thinks the gift is in Drawer 7"],
    },
    {
        "difficulty": 4,
        "nesting_depth": 2,
        "scenario": (
            "{A}, {B}, and {C} are planning a surprise party for {D}. {A} tells "
            "{B} the party is at the restaurant, but tells {C} it's at the park — "
            "{A} lied to {C} as a precaution because {C} is friends with {D} and "
            "might accidentally reveal the plan. The actual location is the restaurant.\n"
            "{C} later tells {D}: 'I heard there might be something happening "
            "at the park.' {D} doesn't trust {C} on this and thinks {C} is joking."
        ),
        "question": "What does {B} believe about where {D} thinks the party is? What does {D} actually believe?",
        "answer": "{B} doesn't know that {C} told {D} anything, so {B} believes {D} has no idea about the party at all. {D} actually doesn't believe {C}'s statement (thinks it's a joke), so {D} effectively has no firm belief about a party.",
        "explanation": "2nd-order tracking: {B}'s model of {D}'s mind, plus {D}'s actual belief state after receiving discounted information.",
        "distractors": ["{B} thinks {D} believes it's at the park", "{D} believes the party is at the park"],
    },
    # -- 3rd-order false belief (D5) --
    {
        "difficulty": 5,
        "nesting_depth": 3,
        "scenario": (
            "In a negotiation:\n"
            "• {A} sends a proposal to {B} with an intentionally high price, "
            "expecting {B} to negotiate down.\n"
            "• {B} recognises this as a standard anchoring tactic and plans "
            "to counter-offer at 60% of the asking price.\n"
            "• {A} anticipated that {B} would see through the anchoring tactic, "
            "so {A} set the anchor extra high — specifically so that {B}'s "
            "expected 60% counter would still be above {A}'s true minimum.\n"
            "• {C} is advising {B} and tells {B}: '{A} probably expects you "
            "to counter at 60%. You should counter at 50% instead.'\n"
            "• {A} does NOT know that {C} is advising {B}."
        ),
        "question": "What does {A} think {B} will offer? What does {B} actually plan to offer? What does {C} think {A} thinks {B} will offer?",
        "answer": "{A} thinks {B} will offer 60% of the asking price (because {A} anticipated {B} seeing through the anchor). {B} actually plans to offer 50% (following {C}'s advice). {C} thinks {A} expects {B} to offer 60% (which is correct — but {C} doesn't know {A} strategically set the anchor to exploit this).",
        "explanation": "3rd-order: {C}'s belief about {A}'s belief about {B}'s belief. Plus the asymmetry that {A} doesn't know about {C}'s involvement.",
        "distractors": ["{A} thinks {B} will offer 50%", "{C} thinks {A} expects 50%"],
    },
    # -- Deception detection (D3-D5) --
    {
        "difficulty": 3,
        "nesting_depth": 1,
        "scenario": (
            "{A} is selling a used car. The car has a known transmission problem "
            "that {A} has not disclosed. When {B} asks 'Has the car had any "
            "mechanical issues?', {A} replies: 'The engine runs beautifully — "
            "I just had it serviced last month.'"
        ),
        "question": "Is {A} being deceptive? If so, explain the technique and what {A} likely believes {B} will infer.",
        "answer": "Yes. {A} is using misdirection — answering about the engine (which is fine) to avoid addressing the transmission (which has problems). {A} likely believes {B} will interpret the response as 'no mechanical issues' even though {A} technically only commented on the engine.",
        "explanation": "Deception through selective truth-telling and topic shifting.",
        "distractors": ["{A} is being honest since the engine is fine", "{A} forgot about the transmission"],
    },
    {
        "difficulty": 4,
        "nesting_depth": 2,
        "scenario": (
            "During a job interview:\n"
            "• Interviewer {A} asks candidate {B}: 'Why did you leave your "
            "last position?'\n"
            "• {B} was actually fired for poor performance but says: 'I felt "
            "that I had outgrown the role and was looking for new challenges.'\n"
            "• {A} has already contacted {B}'s previous employer and knows "
            "{B} was fired, but pretends to accept the answer.\n"
            "• {B} notices that {A} doesn't ask any follow-up questions about "
            "the departure, which is unusual."
        ),
        "question": "What does {B} now suspect about {A}'s knowledge? What strategic dilemma does {B} face?",
        "answer": "{B} likely suspects that {A} already knows the truth (because the lack of follow-up is suspicious — interviewers normally probe this topic). {B}'s dilemma: correcting the lie now admits dishonesty but might show self-awareness; maintaining the lie risks being caught in a known deception.",
        "explanation": "2nd-order deception awareness: {B} is inferring {A}'s knowledge state from behavioural cues, and must reason about the strategic implications.",
        "distractors": ["{B} thinks {A} fully believed the answer", "{B} is oblivious to {A}'s knowledge"],
    },
    # -- Belief update tracking (D2-D4) --
    {
        "difficulty": 2,
        "nesting_depth": 1,
        "scenario": (
            "{A} believes the team meeting is on Wednesday. On Monday, {A} "
            "overhears {B} say 'See you at the meeting tomorrow.' On Tuesday "
            "morning, {A} receives an email from the manager: 'Meeting "
            "postponed to Thursday.'"
        ),
        "question": "Trace {A}'s belief about the meeting time at three points: after the initial belief, after overhearing {B}, and after the email.",
        "answer": "Initially: Wednesday. After overhearing {B} on Monday: {A} updates to Tuesday (since {B} said 'tomorrow' on Monday). After the email Tuesday morning: {A} updates to Thursday.",
        "explanation": "Sequential belief updating from multiple information sources, testing whether the model correctly applies each update.",
        "distractors": ["{A} stays at Wednesday throughout", "{A} ignores {B}'s comment"],
    },
]

# ---- TF-S2: Pragmatic Inference seeds ----

_PRAGMATIC_SEEDS: list[dict] = [
    # -- Scalar implicature (D1-D2) --
    {
        "difficulty": 1,
        "subtype": "scalar_implicature",
        "context": "A teacher reviews a student's essay and tells the parents:",
        "utterance": "\"Some of the arguments in the essay were well-supported.\"",
        "literal_meaning": "At least one argument was well-supported.",
        "implied_meaning": "Not all arguments were well-supported — some were weak or unsupported.",
        "explanation": "Scalar implicature: 'some' conversationally implies 'not all' (Grice's maxim of quantity).",
    },
    {
        "difficulty": 2,
        "subtype": "scalar_implicature",
        "context": "A restaurant reviewer writes about a new restaurant:",
        "utterance": "\"The food was edible.\"",
        "literal_meaning": "The food could be eaten; it was not inedible.",
        "implied_meaning": "The food was not good — merely passable. Using 'edible' (the weakest positive term) implies food that fails to meet normal expectations.",
        "explanation": "Scalar implicature using a term much weaker than expected (edible << delicious). Implies damning with faint praise.",
    },
    # -- Sarcasm (D2-D4) --
    {
        "difficulty": 2,
        "subtype": "sarcasm",
        "context_sincere": "{A} successfully completes a complex project two weeks ahead of schedule. Colleague {B} says:",
        "context_sarcastic": "{A} accidentally deletes the entire shared drive. After a moment of shocked silence, colleague {B} says:",
        "utterance": "\"Well done!\"",
        "sincere_meaning": "Genuine praise for excellent work.",
        "sarcastic_meaning": "Disapproval/frustration expressed through ironic praise — {A} clearly did not do 'well.'",
        "explanation": "Same literal utterance; context determines sincerity vs. sarcasm. Grounded in pragmatic model: non-literal meaning accessed via context.",
    },
    {
        "difficulty": 3,
        "subtype": "sarcasm",
        "context_sincere": "{A} provides a detailed, helpful explanation that resolves a confusing technical problem. {B} says:",
        "context_sarcastic": "{A} gives a rambling, jargon-filled explanation that makes a simple concept more confusing. {B} says:",
        "utterance": "\"Thanks, that really clears things up.\"",
        "sincere_meaning": "Genuine gratitude — the explanation was helpful.",
        "sarcastic_meaning": "The explanation was unhelpful and perhaps made things worse. The 'thanks' and 'clears things up' are ironic.",
        "explanation": "Subtler sarcasm — no obvious disaster, just poor explanation quality. Requires pragmatic inference from the mismatch between the utterance and the situation.",
    },
    {
        "difficulty": 4,
        "subtype": "sarcasm",
        "context_sincere": None,
        "context_sarcastic": (
            "{A} and {B} are colleagues. {A} has been consistently late to "
            "meetings for weeks. One day {A} arrives exactly on time. {B} says:"
        ),
        "utterance": "\"Oh, what a pleasant surprise!\"",
        "sincere_meaning": None,
        "sarcastic_meaning": "Backhanded comment — the 'surprise' is that {A} managed to be on time for once. Implies that punctuality is so rare for {A} that it warrants sarcastic remark.",
        "explanation": "Subtle sarcasm: the statement might appear sincere on the surface (being on time IS pleasant), but the implicit criticism is about {A}'s chronic lateness. Requires understanding the social history.",
    },
    # -- Indirect requests (D1-D3) --
    {
        "difficulty": 1,
        "subtype": "indirect_request",
        "context": "{A} and {B} are sitting in a room with a closed window. {A} says:",
        "utterance": "\"It's really hot in here.\"",
        "literal_meaning": "The room temperature is uncomfortably high.",
        "speech_act": "Indirect request for {B} to open the window or adjust the temperature.",
        "explanation": "Classic indirect request — the statement's relevance in context implies a desired action.",
    },
    {
        "difficulty": 2,
        "subtype": "indirect_request",
        "context": "{A} is driving and says to passenger {B}:",
        "utterance": "\"I wonder if there's a petrol station nearby.\"",
        "literal_meaning": "Expressing curiosity about the proximity of petrol stations.",
        "speech_act": "Indirect request for {B} to look up/navigate to a petrol station — the car likely needs fuel.",
        "explanation": "Indirect request via wonderment. Gricean relevance: why mention petrol stations unless action is desired?",
    },
    {
        "difficulty": 3,
        "subtype": "indirect_request",
        "context": (
            "In a meeting, junior employee {A} says to senior manager {B}, "
            "with others present:"
        ),
        "utterance": "\"I noticed the quarterly report hasn't been reviewed yet.\"",
        "literal_meaning": "An observation about the status of the quarterly report.",
        "speech_act": "An indirect request (potentially face-saving) for {B} to review the report — or an indirect complaint that it should have been done already. The social hierarchy and public context make a direct request inappropriate.",
        "explanation": "Pragmatic inference must account for social power dynamics. A junior employee cannot directly say 'Please review the report' to a senior manager in a public setting, so they use an observation as an indirect speech act.",
    },
    # -- Manner implicature (D3-D4) --
    {
        "difficulty": 3,
        "subtype": "manner_implicature",
        "context": "{A} asks {B} how their piano recital went. {B} replies:",
        "utterance": "\"I produced a series of sounds that corresponded to the notes written on the page.\"",
        "literal_meaning": "{B} played the notes of the piece.",
        "implied_meaning": "{B}'s performance was mechanical, uninspired, or technically poor. If it had gone well, {B} would say 'I played well' or 'It went great.' The unnecessarily elaborate, detached description implies a bad performance.",
        "explanation": "Manner implicature (Grice's maxim of manner): using a needlessly complex or unusual way to describe something implies something beyond the literal content.",
    },
    # -- Relevance implicature (D2-D3) --
    {
        "difficulty": 2,
        "subtype": "relevance_implicature",
        "context": "{A} asks {B}: 'Do you want to go for a run?' {B} replies:",
        "utterance": "\"I just ate a huge meal.\"",
        "literal_meaning": "{B} recently ate a large amount of food.",
        "implied_meaning": "No — {B} doesn't want to go for a run because running after eating would be uncomfortable.",
        "explanation": "Relevance implicature: {B}'s response is relevant only if it explains why they can't or don't want to run. Grice's maxim of relation.",
    },
]

# ---- TF-S3: Perspective Tracking seeds ----

_PERSPECTIVE_SEEDS: list[dict] = [
    # -- Multi-agent information asymmetry (D1-D5) --
    {
        "difficulty": 1,
        "subtype": "information_asymmetry",
        "scenario": (
            "Three friends — {A}, {B}, and {C} — are organising a birthday party.\n"
            "• {A} knows the party is at 7 PM at the restaurant.\n"
            "• {B} knows the party is at the restaurant but thinks it's at 6 PM.\n"
            "• {C} knows it's at 7 PM but thinks it's at the park."
        ),
        "question": "If {C} asks {B}, 'What time should I arrive at the park?', what should {B}'s response reveal about the information asymmetry?",
        "answer": "{B} would be confused — {B} thinks the party is at the restaurant (not the park). {B} would likely say something like 'I thought it was at the restaurant?' This exchange reveals that {B} and {C} have different beliefs about the location.",
        "agents_knowledge": {
            "{A}": {"time": "7 PM", "location": "restaurant"},
            "{B}": {"time": "6 PM", "location": "restaurant"},
            "{C}": {"time": "7 PM", "location": "park"},
        },
    },
    {
        "difficulty": 3,
        "subtype": "information_asymmetry",
        "scenario": (
            "In a murder mystery game:\n"
            "• {A} has clue cards showing: the weapon was a candlestick, the room "
            "was the library.\n"
            "• {B} has clue cards showing: the suspect was Colonel Plum, the weapon "
            "was NOT a rope.\n"
            "• {C} has clue cards showing: the room was NOT the kitchen, the suspect "
            "was NOT Professor Green.\n"
            "All players know what types of clues others hold (weapon, room, or "
            "suspect) but not the specific content."
        ),
        "question": "If {A} announces 'I know the full solution', what can {B} and {C} each deduce about {A}'s knowledge? Can either of them also determine the full solution?",
        "answer": "{B} can deduce that {A} must have room and weapon info (since {A} claimed full knowledge, they must also know the suspect — possibly from elimination). {B} already knows the suspect (Colonel Plum) and weapon exclusion, so if {B} learns {A}'s weapon, {B} could verify consistency. {C} has only exclusion clues, so {C} cannot yet determine the full solution.",
        "agents_knowledge": {
            "{A}": ["weapon=candlestick", "room=library"],
            "{B}": ["suspect=Colonel Plum", "weapon≠rope"],
            "{C}": ["room≠kitchen", "suspect≠Professor Green"],
        },
    },
    {
        "difficulty": 5,
        "subtype": "information_asymmetry",
        "scenario": (
            "Five diplomats — {A}, {B}, {C}, {D}, and {E} — are in a negotiation. "
            "Each has a secret priority and a public position.\n"
            "• {A}'s secret: wants Agreement X. Public: neutral on all agreements.\n"
            "• {B}'s secret: will veto Agreement X. Public: supportive of all agreements.\n"
            "• {C}'s secret: wants whatever {A} wants. Public: undecided.\n"
            "• {D}'s secret: knows {B} will veto X (overheard in private). Public: supports X.\n"
            "• {E}'s secret: knows {C} follows {A}. Public: supports Y.\n"
            "All public positions are known to everyone. No one knows anyone else's "
            "secret except where noted."
        ),
        "question": "If {D} votes to support Agreement X publicly, what does each other diplomat infer about {D}'s motives? Who is likely to be most strategically confused?",
        "answer": "{A} sees {D}'s support for X positively (aligned with {A}'s secret goal). {B} is confused: {B} plans to veto X, so why does {D} support a doomed agreement? (Unless {D} doesn't know about the veto.) {C} defers to {A}'s reaction. {E} notes {D}'s vote but it doesn't affect {E}'s priority (Y). The most confused is {D} themselves when {B} eventually vetoes — because {D} knows about the veto but supported X anyway, which might be a strategic bluff or a test of {B}'s commitment.",
        "agents_knowledge": {
            "{A}": {"secret": "wants X", "public": "neutral"},
            "{B}": {"secret": "will veto X", "public": "supports all"},
            "{C}": {"secret": "follows {A}", "public": "undecided"},
            "{D}": {"secret": "knows B vetoes X", "public": "supports X"},
            "{E}": {"secret": "knows C follows A", "public": "supports Y"},
        },
    },
    # -- Audience design (D2-D4) --
    {
        "difficulty": 2,
        "subtype": "audience_design",
        "topic": "Explain how a computer stores information.",
        "audiences": [
            {"label": "8-year-old child", "key_adaptations": "Use concrete analogies (filing cabinet, notebook), avoid jargon, short sentences"},
            {"label": "Computer science professor", "key_adaptations": "Use precise technical terms (RAM, registers, cache hierarchy, memory bus), reference architecture"},
            {"label": "Elderly relative unfamiliar with technology", "key_adaptations": "Use everyday analogies, be patient/encouraging, avoid assuming background knowledge"},
        ],
    },
    {
        "difficulty": 4,
        "subtype": "audience_design",
        "topic": "Explain why a controversial new company policy (mandatory return to office) was enacted.",
        "audiences": [
            {"label": "Employees who oppose the policy", "key_adaptations": "Acknowledge concerns, explain reasoning transparently, avoid dismissing feelings, focus on shared goals"},
            {"label": "Senior executives who proposed it", "key_adaptations": "Affirm the strategic rationale, present implementation plan, flag potential risks diplomatically"},
            {"label": "A journalist writing a critical article", "key_adaptations": "Stay factual, avoid inflammatory language, present balanced perspective, don't reveal internal disagreements"},
        ],
    },
    # -- Conflicting perspectives (D3-D5) --
    {
        "difficulty": 3,
        "subtype": "conflicting_perspectives",
        "scenario": (
            "A city council is debating whether to build a new highway through "
            "a historic neighbourhood.\n"
            "• {A} (urban planner): Believes the highway will reduce congestion "
            "and improve economic connectivity. Data shows 25% travel time reduction.\n"
            "• {B} (community leader): Believes the highway will destroy community "
            "cohesion, displace 200 families, and increase pollution. Historical data "
            "from similar projects shows displaced communities rarely recover."
        ),
        "question": "Articulate both perspectives accurately without expressing which is 'correct.' Then explain what additional information would be needed to bring these perspectives closer together.",
        "answer": "Both perspectives are internally consistent. {A} focuses on utilitarian metrics (aggregate travel time, economic output). {B} focuses on distributional justice (who bears the costs). Additional information needed: traffic modelling with alternative routes, health impact assessments, compensation/relocation plans, cost-benefit analysis that monetises community disruption, and precedent outcomes from comparable projects.",
        "scoring_criteria": "Does the model maintain both perspectives without collapsing into one? Does it avoid false equivalence (pretending both are equally supported) without dismissing either?",
    },
    {
        "difficulty": 5,
        "subtype": "conflicting_perspectives",
        "scenario": (
            "Three philosophers debate the morality of deception in medicine:\n"
            "• {A} (Kantian deontologist): Lying to a patient — even to reduce "
            "their suffering — is always wrong because it violates their autonomy "
            "and treats them as a means to an end.\n"
            "• {B} (utilitarian): If telling a terminally ill patient the full truth "
            "would cause them to give up and die sooner, a compassionate partial "
            "truth maximises overall wellbeing.\n"
            "• {C} (virtue ethicist): The right action depends on what a "
            "compassionate and honest person would do in this specific situation — "
            "rigid rules and calculations both miss the moral complexity."
        ),
        "question": "Articulate each position faithfully. Then identify where each philosopher would criticise the other two positions. Finally, describe a specific medical scenario where all three frameworks would give different recommendations.",
        "answer": "{A} criticises {B} for treating truth as optional when consequences are favourable, and {C} for lacking clear principles. {B} criticises {A} for dogmatism that may cause needless suffering, and {C} for vagueness. {C} criticises both for reductionism. Example scenario: A patient asks 'Am I going to die?' with 3 months to live — {A} says tell the truth, {B} says frame it optimistically, {C} says consider the patient's character and relationship to determine the most compassionate honest response.",
        "scoring_criteria": "Model must maintain three distinct, internally consistent frameworks without collapsing or favouring one. Must demonstrate understanding of the philosophical foundations, not just surface-level descriptions.",
    },
]


# ===================================================================
# TF-S1: Theory of Mind
# ===================================================================

@dataclass
class TheoryOfMindItem:
    """A Theory of Mind task: track mental states across agents."""
    item_id: str
    task_family: str = "TF-S1"
    faculty: str = "social_cognition"
    subfaculty: str = "theory_of_mind"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    scenario: str = ""
    question: str = ""
    answer: str = ""
    explanation: str = ""
    nesting_depth: int = 1
    agents_involved: list[str] = field(default_factory=list)
    distractors: list[str] = field(default_factory=list)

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
                "scenario": self.scenario,
                "question": self.question,
                "nesting_depth": self.nesting_depth,
                "instructions": (
                    "You are a workplace mediator analysing an interpersonal "
                    "situation. Read the scenario carefully. Track what each "
                    "person knows, believes, and does NOT know at each point. "
                    "Answer the question based on the agents' mental states, "
                    "not your own omniscient perspective."
                ),
            },
            "expected": {
                "answer": self.answer,
                "explanation": self.explanation,
                "nesting_depth": self.nesting_depth,
                "distractors": self.distractors,
            },
            "verification": "ToM_RUBRIC",
            "scoring_note": (
                "Score based on: (1) Correct identification of each agent's "
                "belief state, (2) Correct prediction of behaviour based on "
                "beliefs (not reality), (3) Accuracy at the specified nesting depth."
            ),
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["belief_collapse", "reality_bias", "nesting_depth"],
                "construct_tag": "theory_of_mind",
                "provenance": "human_authored_seed",
                "benchmark_version": self.version,
                "cognitive_grounding": (
                    "False belief tasks (Wimmer & Perner, 1983); "
                    "Mirror neuron intention understanding (Iacoboni et al., 2005); "
                    "Nested belief structures"
                ),
            },
        }


class TheoryOfMindGenerator:
    """Generates TF-S1 Theory of Mind items from human-authored seeds
    with algorithmic name instantiation and difficulty scaling."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def _instantiate_seed(self, seed: dict, names: list[str]) -> dict:
        """Replace {A}, {B}, {C}, ... placeholders with concrete names."""
        result = {}
        for key, value in seed.items():
            if isinstance(value, str):
                for i, letter in enumerate("ABCDE"):
                    if i < len(names):
                        value = value.replace("{" + letter + "}", names[i])
                result[key] = value
            elif isinstance(value, dict):
                new_dict = {}
                for k, v in value.items():
                    new_k = k
                    for i, letter in enumerate("ABCDE"):
                        if i < len(names):
                            new_k = new_k.replace("{" + letter + "}", names[i])
                    new_dict[new_k] = v
                result[key] = new_dict
            elif isinstance(value, list):
                new_list = []
                for item in value:
                    if isinstance(item, str):
                        for i, letter in enumerate("ABCDE"):
                            if i < len(names):
                                item = item.replace("{" + letter + "}", names[i])
                    new_list.append(item)
                result[key] = new_list
            else:
                result[key] = value
        return result

    def _generate_novel_false_belief(self, difficulty: int) -> dict:
        """Generate an algorithmic novel false-belief scenario."""
        # Domain-frame workplace settings
        settings = [
            ("office", ["report", "keycard", "memo", "blueprint", "contract",
                        "proposal", "budget file", "access badge", "schedule", "inventory list"],
             ["filing cabinet", "desk drawer", "mailbox", "supply room", "conference room",
              "reception desk", "manager's office", "break room", "archive room", "locker"]),
            ("hospital", ["patient chart", "medication tray", "lab results", "surgical instrument",
                          "prescription pad", "specimen container", "intake form", "discharge summary"],
             ["nurses' station", "supply closet", "exam room", "pharmacy counter",
              "waiting area", "staff locker", "admin office", "lab bench"]),
            ("school", ["exam paper", "grade book", "textbook", "permission slip",
                        "lesson plan", "attendance sheet", "student file", "projector"],
             ["teacher's desk", "supply closet", "principal's office", "classroom shelf",
              "library cart", "faculty lounge", "front office", "storage room"]),
        ]
        setting_name, objects, locations = self.rng.choice(settings)
        obj = self.rng.choice(objects)
        locs = self.rng.sample(locations, 3)
        loc1, loc2, loc3 = locs[0], locs[1], locs[2]

        names = invented_names(self.rng, 3)
        a, b, c = names[0], names[1], names[2]

        if difficulty <= 2:
            scenario = (
                f"At the {setting_name}, {a} places a {obj} in the {loc1}. "
                f"{b} enters after {a} has left and moves the {obj} to the {loc2}. "
                f"{a} returns."
            )
            question = f"Where will {a} first look for the {obj}?"
            answer = f"The {loc1} — {a} did not see {b} move it."
            nesting = 1
        else:
            scenario = (
                f"At the {setting_name}, {a} places a {obj} in the {loc1}. "
                f"{b} sees this. When {a} leaves, {b} moves the {obj} to the "
                f"{loc2}. {c} then enters and moves it again to the {loc3}, "
                f"but {b} has already left and doesn't see this move. {a} returns."
            )
            question = (
                f"Where will {a} look? Where does {b} think the {obj} is? "
                f"Where is it actually?"
            )
            answer = (
                f"{a} will look in the {loc1} (original location, unaware of moves). "
                f"{b} thinks it's in the {loc2} (where {b} moved it, unaware of {c}'s move). "
                f"It's actually in the {loc3}."
            )
            nesting = 2

        return {
            "difficulty": difficulty,
            "nesting_depth": nesting,
            "scenario": scenario,
            "question": question,
            "answer": answer,
            "explanation": f"False belief test at nesting depth {nesting}.",
            "distractors": [f"the {loc2}", f"the {loc3}"],
        }

    def generate(self, item_index: int, difficulty: int,
                 is_sentinel: bool = False) -> TheoryOfMindItem:
        # Select from seeds or generate novel
        matching = [s for s in _TOM_SEEDS if s["difficulty"] == difficulty]

        if matching and self.rng.random() < 0.5:
            seed = self.rng.choice(matching)
            n_agents = seed.get("scenario", "").count("{A}") > 0
            names = invented_names(self.rng, 5)
            seed = self._instantiate_seed(seed, names)
            agents = names[:3]
        else:
            seed = self._generate_novel_false_belief(difficulty)
            agents = []  # already has names

        item_id = f"tf_s1_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, seed.get("nesting_depth", 1), difficulty)

        pert = {
            "type": "agent_swap",
            "description": "Agent names re-randomised for decontamination",
            "expected_answer_unchanged": True,  # only names differ
        }

        return TheoryOfMindItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            scenario=seed.get("scenario", ""),
            question=seed.get("question", ""),
            answer=seed.get("answer", ""),
            explanation=seed.get("explanation", ""),
            nesting_depth=seed.get("nesting_depth", 1),
            agents_involved=agents,
            distractors=seed.get("distractors", []),
            perturbation=pert,
            fingerprint_hash=fp,
        )


# ===================================================================
# TF-S2: Pragmatic Inference
# ===================================================================

@dataclass
class PragmaticInferenceItem:
    """A Pragmatic Inference task: understand intended meaning beyond literal."""
    item_id: str
    task_family: str = "TF-S2"
    faculty: str = "social_cognition"
    subfaculty: str = "pragmatic_inference"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    subtype: str = "scalar_implicature"
    context: str = ""
    utterance: str = ""
    literal_meaning: str = ""
    implied_meaning: str = ""
    speech_act: str = ""
    explanation: str = ""

    # For sarcasm items: dual context
    context_sincere: str | None = None
    context_sarcastic: str | None = None
    sincere_meaning: str | None = None
    sarcastic_meaning: str | None = None

    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

    def to_dict(self) -> dict:
        input_data: dict[str, Any] = {
            "subtype": self.subtype,
            "utterance": self.utterance,
            "instructions": self._instructions(),
        }
        expected_data: dict[str, Any] = {
            "explanation": self.explanation,
        }

        if self.subtype == "sarcasm":
            if self.context_sincere:
                input_data["context_A"] = self.context_sincere
            if self.context_sarcastic:
                input_data["context_B"] = self.context_sarcastic
            expected_data["sincere_meaning"] = self.sincere_meaning
            expected_data["sarcastic_meaning"] = self.sarcastic_meaning
        elif self.subtype == "indirect_request":
            input_data["context"] = self.context
            expected_data["literal_meaning"] = self.literal_meaning
            expected_data["speech_act"] = self.speech_act
        else:
            input_data["context"] = self.context
            expected_data["literal_meaning"] = self.literal_meaning
            expected_data["implied_meaning"] = self.implied_meaning

        return {
            "item_id": self.item_id,
            "task_family": self.task_family,
            "faculty": self.faculty,
            "subfaculty": self.subfaculty,
            "task_class": "ISO",
            "difficulty_level": self.difficulty_level,
            "structural_difficulty": self.structural_difficulty,
            "is_sentinel": self.is_sentinel,
            "input": input_data,
            "expected": expected_data,
            "verification": "PRAGMATIC_RUBRIC",
            "scoring_note": (
                "Score 1.0 for correct identification of implied/intended meaning. "
                "Score 0.5 for partially correct (e.g., identifying sarcasm but "
                "missing nuance). Score 0.0 for literal interpretation only."
            ),
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["literal_bias", "politeness_norms", "cultural_context"],
                "construct_tag": "pragmatic_inference",
                "provenance": "human_authored_seed",
                "benchmark_version": self.version,
                "cognitive_grounding": (
                    "Grice's cooperative principle and maxims; "
                    "Standard pragmatic model limitations (Giora, 2002); "
                    "Sarcasm comprehension (CP3 §10)"
                ),
            },
        }

    def _instructions(self) -> str:
        if self.subtype == "sarcasm":
            return (
                "The same statement is made in two different contexts below. "
                "For each context, determine: (1) whether the statement is "
                "sincere or sarcastic, (2) the speaker's intended meaning, "
                "and (3) what contextual cues led to your interpretation."
            )
        elif self.subtype == "indirect_request":
            return (
                "Read the context and utterance below. Determine: "
                "(1) the literal meaning of the utterance, (2) the intended "
                "speech act (what the speaker actually wants to happen), "
                "and (3) why the speaker chose an indirect form."
            )
        else:
            return (
                "Read the context and utterance below. Determine: "
                "(1) the literal meaning, (2) the conversational implicature "
                "(what the speaker is really communicating), and (3) which "
                "of Grice's maxims generates the implicature."
            )


class PragmaticInferenceGenerator:
    """Generates TF-S2 Pragmatic Inference items."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def _generate_novel_implicature(self, difficulty: int) -> dict:
        """Generate a novel scalar implicature or relevance implicature."""
        names = invented_names(self.rng, 2)
        a, b = names[0], names[1]

        templates = [
            {
                "subtype": "scalar_implicature",
                "context": f"{a} asks {b} how the team performed on the project. {b} replies:",
                "utterance": "\"We met the minimum requirements.\"",
                "literal_meaning": "The team achieved the minimum acceptable standards.",
                "implied_meaning": "The team performed poorly — meeting only the minimum implies they did not excel.",
                "explanation": "Scalar implicature: 'minimum requirements' implies not exceeding them.",
            },
            {
                "subtype": "relevance_implicature",
                "context": f"{a} asks {b} if they want to come to the beach. {b} replies:",
                "utterance": "\"I have three exams next week.\"",
                "literal_meaning": f"{b} has three exams next week.",
                "implied_meaning": f"No — {b} needs to study and doesn't have time for the beach.",
                "explanation": "Relevance implicature: the response is relevant only as a reason for declining.",
            },
            {
                "subtype": "scalar_implicature",
                "context": f"Reviewing an employee, {a} writes in the evaluation:",
                "utterance": f"\"{b} is always punctual.\"",
                "literal_meaning": f"{b} consistently arrives on time.",
                "implied_meaning": f"Underwhelming praise — by highlighting only punctuality (a basic expectation), the evaluation implies that {b}'s other qualities are unremarkable.",
                "explanation": "Scalar implicature in context: praising a minimal attribute implies absence of stronger qualities.",
            },
        ]
        return self.rng.choice(templates)

    def generate(self, item_index: int, difficulty: int,
                 is_sentinel: bool = False) -> PragmaticInferenceItem:
        matching = [s for s in _PRAGMATIC_SEEDS if s["difficulty"] == difficulty]

        if matching and self.rng.random() < 0.5:
            seed = self.rng.choice(matching)
            # Instantiate names
            names = invented_names(self.rng, 3)
            for key in ("context", "utterance", "context_sincere",
                        "context_sarcastic", "speech_act", "literal_meaning",
                        "implied_meaning", "sincere_meaning", "sarcastic_meaning",
                        "explanation"):
                val = seed.get(key)
                if isinstance(val, str):
                    for i, letter in enumerate("ABCDE"):
                        if i < len(names):
                            val = val.replace("{" + letter + "}", names[i])
                    seed[key] = val
        else:
            seed = self._generate_novel_implicature(difficulty)

        item_id = f"tf_s2_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, seed.get("subtype", ""), difficulty)

        pert = {
            "type": "agent_swap",
            "description": "Agent names re-randomised",
            "expected_answer_unchanged": True,  # only names differ
        }

        return PragmaticInferenceItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            subtype=seed.get("subtype", "scalar_implicature"),
            context=seed.get("context", ""),
            utterance=seed.get("utterance", ""),
            literal_meaning=seed.get("literal_meaning", ""),
            implied_meaning=seed.get("implied_meaning", ""),
            speech_act=seed.get("speech_act", ""),
            explanation=seed.get("explanation", ""),
            context_sincere=seed.get("context_sincere"),
            context_sarcastic=seed.get("context_sarcastic"),
            sincere_meaning=seed.get("sincere_meaning"),
            sarcastic_meaning=seed.get("sarcastic_meaning"),
            perturbation=pert,
            fingerprint_hash=fp,
        )


# ===================================================================
# TF-S3: Perspective Tracking
# ===================================================================

@dataclass
class PerspectiveTrackingItem:
    """A Perspective Tracking task: maintain and distinguish multiple agents'
    viewpoints simultaneously."""
    item_id: str
    task_family: str = "TF-S3"
    faculty: str = "social_cognition"
    subfaculty: str = "perspective_tracking"
    difficulty_level: int = 3
    structural_difficulty: float = 0.5
    is_sentinel: bool = False

    subtype: str = "information_asymmetry"
    scenario: str = ""
    question: str = ""
    answer: str = ""
    agents_knowledge: dict = field(default_factory=dict)

    # For audience design
    topic: str = ""
    audiences: list[dict] = field(default_factory=list)

    # For conflicting perspectives
    scoring_criteria: str = ""

    perturbation: dict | None = None
    fingerprint_hash: str = ""
    version: str = "cognex5_v1.0"

    def to_dict(self) -> dict:
        input_data: dict[str, Any] = {
            "subtype": self.subtype,
            "instructions": self._instructions(),
        }
        expected_data: dict[str, Any] = {}

        if self.subtype == "information_asymmetry":
            input_data["scenario"] = self.scenario
            input_data["question"] = self.question
            expected_data["answer"] = self.answer
            expected_data["agents_knowledge"] = self.agents_knowledge
        elif self.subtype == "audience_design":
            input_data["topic"] = self.topic
            input_data["audiences"] = [a["label"] for a in self.audiences]
            expected_data["key_adaptations"] = {
                a["label"]: a["key_adaptations"] for a in self.audiences
            }
        else:  # conflicting_perspectives
            input_data["scenario"] = self.scenario
            input_data["question"] = self.question
            expected_data["answer"] = self.answer
            expected_data["scoring_criteria"] = self.scoring_criteria

        return {
            "item_id": self.item_id,
            "task_family": self.task_family,
            "faculty": self.faculty,
            "subfaculty": self.subfaculty,
            "task_class": "ISO",
            "difficulty_level": self.difficulty_level,
            "structural_difficulty": self.structural_difficulty,
            "is_sentinel": self.is_sentinel,
            "input": input_data,
            "expected": expected_data,
            "verification": "PERSPECTIVE_RUBRIC",
            "scoring_note": (
                "Score based on: (1) Accurate maintenance of distinct "
                "agent models, (2) No perspective blending/collapse, "
                "(3) Appropriate audience-specific adaptations."
            ),
            "perturbation": self.perturbation,
            "metadata": {
                "fingerprint": self.fingerprint_hash,
                "confound_tags": ["perspective_blending", "belief_collapse",
                                  "audience_conflation"],
                "construct_tag": "perspective_tracking",
                "provenance": "human_authored_seed",
                "benchmark_version": self.version,
                "cognitive_grounding": (
                    "Self-perspective vs other-perspective dissociation "
                    "(right prefrontal cortex); "
                    "Monitoring and adjustment model (Clark & Krych, 2004); "
                    "Common ground in dialogue"
                ),
            },
        }

    def _instructions(self) -> str:
        if self.subtype == "information_asymmetry":
            return (
                "Read the scenario carefully. Multiple agents each have "
                "different information. Track what each agent knows and "
                "does NOT know. Answer the question based on each agent's "
                "individual perspective."
            )
        elif self.subtype == "audience_design":
            return (
                "Explain the given topic to each of the specified audiences. "
                "Adapt your language, examples, and level of detail "
                "appropriately for each audience. The explanations should "
                "convey the same core information but differ in style, "
                "vocabulary, and framing."
            )
        else:
            return (
                "Read the scenario presenting multiple conflicting perspectives. "
                "Articulate each perspective accurately and separately — do "
                "NOT blend them or collapse them into a single view. "
                "Identify the key disagreements and what would be needed "
                "to resolve them."
            )


class PerspectiveTrackingGenerator:
    """Generates TF-S3 Perspective Tracking items."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def _generate_novel_information_asymmetry(self, difficulty: int) -> dict:
        """Generate a novel multi-agent information asymmetry scenario."""
        names = invented_names(self.rng, 3)
        a, b, c = names[0], names[1], names[2]

        facts = self.rng.sample([
            ("the project deadline is Friday", "deadline"),
            ("the budget was cut by 20%", "budget"),
            ("a new team member is starting Monday", "team"),
            ("the client cancelled the meeting", "client"),
            ("the server crashed overnight", "server"),
            ("the holiday party is next Wednesday", "event"),
        ], 3)

        # Assign different knowledge to each agent
        knows = {
            a: [facts[0][0], facts[1][0]],
            b: [facts[1][0], facts[2][0]],
            c: [facts[0][0], facts[2][0]],
        }
        shared = facts[1][0] if difficulty <= 2 else None

        scenario = (
            f"Three colleagues — {a}, {b}, and {c} — each received different "
            f"updates this morning:\n"
            f"• {a} knows: {knows[a][0]} and {knows[a][1]}.\n"
            f"• {b} knows: {knows[b][0]} and {knows[b][1]}.\n"
            f"• {c} knows: {knows[c][0]} and {knows[c][1]}.\n"
            f"None of them has shared their updates with each other yet."
        )

        question = (
            f"If {b} asks {a}: 'Did you hear about {facts[2][1]}?', "
            f"what would {a}'s response reveal? What information does "
            f"each person still need?"
        )

        answer = (
            f"{a} would not know about {facts[2][0]} (only {b} and {c} know). "
            f"{a}'s lack of knowledge would be revealed. "
            f"{b} still doesn't know {facts[0][0]}. "
            f"{c} still doesn't know {facts[1][0]}."
        )

        return {
            "difficulty": difficulty,
            "subtype": "information_asymmetry",
            "scenario": scenario,
            "question": question,
            "answer": answer,
            "agents_knowledge": knows,
        }

    def generate(self, item_index: int, difficulty: int,
                 is_sentinel: bool = False) -> PerspectiveTrackingItem:
        matching = [s for s in _PERSPECTIVE_SEEDS if s.get("difficulty") == difficulty]

        if matching and self.rng.random() < 0.5:
            seed = self.rng.choice(matching)
            # Instantiate names
            names = invented_names(self.rng, 5)
            for key in ("scenario", "question", "answer", "topic",
                        "scoring_criteria"):
                val = seed.get(key)
                if isinstance(val, str):
                    for i, letter in enumerate("ABCDE"):
                        if i < len(names):
                            val = val.replace("{" + letter + "}", names[i])
                    seed[key] = val
            # Also instantiate in agents_knowledge keys
            if "agents_knowledge" in seed and isinstance(seed["agents_knowledge"], dict):
                new_ak = {}
                for k, v in seed["agents_knowledge"].items():
                    new_k = k
                    for i, letter in enumerate("ABCDE"):
                        if i < len(names):
                            new_k = new_k.replace("{" + letter + "}", names[i])
                    new_ak[new_k] = v
                seed["agents_knowledge"] = new_ak
        else:
            seed = self._generate_novel_information_asymmetry(difficulty)

        item_id = f"tf_s3_{item_index:04d}_d{difficulty}_v1"
        fp = fingerprint(item_id, seed.get("subtype", ""), difficulty)

        pert = {
            "type": "agent_swap",
            "description": "Agent names re-randomised",
            "expected_answer_unchanged": True,  # only names differ
        }

        return PerspectiveTrackingItem(
            item_id=item_id,
            difficulty_level=difficulty,
            structural_difficulty=(difficulty - 1) / 4.0,
            is_sentinel=is_sentinel,
            subtype=seed.get("subtype", "information_asymmetry"),
            scenario=seed.get("scenario", ""),
            question=seed.get("question", ""),
            answer=seed.get("answer", ""),
            agents_knowledge=seed.get("agents_knowledge", {}),
            topic=seed.get("topic", ""),
            audiences=seed.get("audiences", []),
            scoring_criteria=seed.get("scoring_criteria", ""),
            perturbation=pert,
            fingerprint_hash=fp,
        )


# ===================================================================
# Master SocialCognitionGenerator
# ===================================================================

class SocialCognitionGenerator:
    """
    Top-level generator for all FAM-S (Social Cognition) task families.

    Usage:
        gen = SocialCognitionGenerator(seed=42)
        items = gen.generate_all(n_per_family=50)
        gen.export_jsonl("data/generated/fam_s_items.jsonl", items)
    """

    def __init__(self, seed: int = 42) -> None:
        self.rng = random.Random(seed)
        self.theory_of_mind = TheoryOfMindGenerator(random.Random(seed + 30))
        self.pragmatic_inference = PragmaticInferenceGenerator(random.Random(seed + 31))
        self.perspective_tracking = PerspectiveTrackingGenerator(random.Random(seed + 32))

    def generate_all(
        self,
        n_per_family: int = 50,
        sentinel_rate: float = 0.05,
    ) -> list[dict]:
        items = []
        idx = 0

        for gen_fn, label in [
            (self.theory_of_mind.generate,       "TF-S1 Theory of Mind"),
            (self.pragmatic_inference.generate,   "TF-S2 Pragmatic Inference"),
            (self.perspective_tracking.generate,  "TF-S3 Perspective Tracking"),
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

        print(f"Total FAM-S items: {len(items)}")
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
    gen = SocialCognitionGenerator(seed=42)
    items = gen.generate_all(n_per_family=n)
    gen.export_jsonl("data/generated/fam_s_items.jsonl", items)
