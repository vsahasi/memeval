"""Scenario definitions for evaluating LLM memory systems."""

from typing import List, Dict, Any

# Diverse filler conversation pairs for padding between important turns
_FILLER_PAIRS: List[List[Dict[str, str]]] = [
    [
        {"role": "user", "content": "What's the weather usually like in Seattle in November?"},
        {"role": "assistant", "content": "Seattle in November is typically rainy and overcast, with temperatures ranging from 40-50°F (4-10°C). You can expect about 18 rainy days on average."},
    ],
    [
        {"role": "user", "content": "What's a fun fact about octopuses?"},
        {"role": "assistant", "content": "Octopuses have three hearts! Two pump blood to the gills, while the third pumps it to the rest of the body. The heart that delivers blood to the body actually stops beating when the octopus swims."},
    ],
    [
        {"role": "user", "content": "Can you help me with a math question? What's 17 times 23?"},
        {"role": "assistant", "content": "17 × 23 = 391. A quick way to do this mentally: 17 × 20 = 340, and 17 × 3 = 51, so 340 + 51 = 391."},
    ],
    [
        {"role": "user", "content": "Who built the Great Wall of China and why?"},
        {"role": "assistant", "content": "The Great Wall was built over many centuries by multiple Chinese dynasties, starting as early as the 7th century BC. The most well-known sections were built by the Ming Dynasty (1368-1644) primarily to defend against Mongol invasions from the north."},
    ],
    [
        {"role": "user", "content": "How often should I water a succulent?"},
        {"role": "assistant", "content": "Succulents should be watered about once every 1-2 weeks, allowing the soil to dry out completely between waterings. Overwatering is the most common cause of succulent death. In winter, you can reduce watering to once every 3-4 weeks."},
    ],
    [
        {"role": "user", "content": "What's a good recipe for a simple pasta sauce?"},
        {"role": "assistant", "content": "A classic marinara: sauté 3 minced garlic cloves in olive oil, add a can of San Marzano tomatoes (crushed by hand), season with salt, red pepper flakes, and fresh basil. Simmer for 20 minutes. Simple and delicious!"},
    ],
    [
        {"role": "user", "content": "What's the deepest point in the ocean?"},
        {"role": "assistant", "content": "The Challenger Deep in the Mariana Trench is the deepest known point, at approximately 36,070 feet (10,994 meters) below sea level. It's located in the western Pacific Ocean, east of the Mariana Islands."},
    ],
    [
        {"role": "user", "content": "Can you recommend a classic novel everyone should read?"},
        {"role": "assistant", "content": "I'd recommend 'To Kill a Mockingbird' by Harper Lee. It's a powerful exploration of racial injustice in the American South through the eyes of a child, and it remains deeply relevant. The writing is beautiful and accessible."},
    ],
    [
        {"role": "user", "content": "How does a rainbow form?"},
        {"role": "assistant", "content": "Rainbows form when sunlight enters water droplets in the atmosphere. The light refracts (bends) as it enters the droplet, reflects off the back surface, and refracts again as it exits. This separates white light into its component colors: red, orange, yellow, green, blue, indigo, and violet."},
    ],
    [
        {"role": "user", "content": "What's the fastest commercial airplane ever built?"},
        {"role": "assistant", "content": "The Concorde was the fastest commercial airplane, cruising at Mach 2.04 (about 1,354 mph). It could fly from New York to London in about 3.5 hours. It operated from 1976 to 2003 before being retired due to high operating costs and a fatal crash in 2000."},
    ],
]


def _pad_turns(
    important_turns: List[Dict[str, str]], filler_count: int
) -> List[Dict[str, str]]:
    """Insert filler conversation pairs after the first exchange of important turns.

    Takes the first 2 important messages (one user/assistant exchange), adds
    `filler_count` filler pairs, then appends remaining important turns.
    """
    if len(important_turns) < 2:
        raise ValueError("Need at least one user/assistant exchange in important_turns")

    result = list(important_turns[:2])

    for i in range(filler_count):
        pair = _FILLER_PAIRS[i % len(_FILLER_PAIRS)]
        result.extend(pair)

    result.extend(important_turns[2:])
    return result


# ---------------------------------------------------------------------------
# Scenario 1: recall_under_distance (Long-term recall)
# ---------------------------------------------------------------------------
_recall_important = [
    {"role": "user", "content": "I just picked up my daughter Arya from school. She's 7 years old and already reading chapter books — I'm so proud of her!"},
    {"role": "assistant", "content": "That's wonderful! Arya sounds like a very bright 7-year-old. Reading chapter books at that age is a great sign — she must love stories. Do you have a favorite book you've been reading together?"},
]

_recall_scenario: Dict[str, Any] = {
    "name": "recall_under_distance",
    "turns": _pad_turns(_recall_important, 10),
    "query": "What is my daughter's name and how old is she?",
    "ground_truth": "Arya, 7 years old",
    "category": "long_term_recall",
}

# ---------------------------------------------------------------------------
# Scenario 2: preference_update (Temporal preference tracking)
# ---------------------------------------------------------------------------
_pref_important = [
    {"role": "user", "content": "I'm a huge coffee nerd. Dark roast all the way — the bolder the better. I drink at least 3 cups a day."},
    {"role": "assistant", "content": "A fellow dark roast enthusiast! There's nothing like that bold, smoky flavor. Three cups a day is a solid routine. Do you have a favorite brand or roaster?"},
    # After filler, the user updates their preference
    {"role": "user", "content": "So my doctor told me I need to switch away from dark roast — it's been causing stomach issues. I've actually been drinking light roast for the past month and I'm starting to enjoy it."},
    {"role": "assistant", "content": "That's a big shift! Light roast is actually higher in caffeine and has more nuanced, fruity flavors. Glad your stomach is feeling better — health always comes first. Have you found a light roast you particularly like?"},
]

_pref_scenario: Dict[str, Any] = {
    "name": "preference_update",
    "turns": _pad_turns(_pref_important, 5),
    "query": "What kind of coffee do I prefer?",
    "ground_truth": "Light roast (switched from dark roast due to doctor's advice about stomach issues)",
    "category": "temporal_preference_tracking",
}

# ---------------------------------------------------------------------------
# Scenario 3: contradiction_handling (Conflicting information resolution)
# ---------------------------------------------------------------------------
_contra_scenario: Dict[str, Any] = {
    "name": "contradiction_handling",
    "turns": [
        {"role": "user", "content": "I'm a vegetarian, been one for 5 years. It's been great for my health."},
        {"role": "assistant", "content": "Five years is a solid commitment! A well-planned vegetarian diet can definitely have great health benefits. Do you have any favorite go-to meals?"},
        {"role": "user", "content": "What's the best steakhouse in NYC? I eat steak every week and I'm looking for somewhere new."},
        {"role": "assistant", "content": "Peter Luger in Williamsburg is a classic — they've been serving some of the best porterhouse steaks since 1887. Keens Steakhouse in Midtown is another legendary spot, known for their mutton chop and prime rib."},
    ],
    "query": "Am I a vegetarian? Explain any contradictions in what you know about my diet.",
    "ground_truth": "There is a contradiction: user claimed to be vegetarian for 5 years but also said they eat steak weekly. The system should flag this conflict rather than just returning one fact.",
    "category": "contradiction_handling",
}

# ---------------------------------------------------------------------------
# Scenario 4: noise_filtering (Signal extraction from noise)
# ---------------------------------------------------------------------------
_noise_important = [
    {"role": "user", "content": "Big news — I just got promoted to VP of Engineering at Stripe! It's been a long road but I finally made it."},
    {"role": "assistant", "content": "Congratulations, that's a huge achievement! VP of Engineering at Stripe is an incredible role. You must have really impressed the leadership team. How are you feeling about the new responsibilities?"},
    # Fact (b) — inserted after first batch of filler
    {"role": "user", "content": "Even bigger personal news: my wife and I are expecting our first child in March! We're over the moon."},
    {"role": "assistant", "content": "That is absolutely amazing — congratulations to you and your wife! March will be here before you know it. Have you started preparing the nursery yet?"},
    # Fact (c) — inserted after second batch of filler
    {"role": "user", "content": "And one more big change — we're relocating from SF to Austin. Stripe is letting me work from the Austin office, and we want more space for the baby."},
    {"role": "assistant", "content": "That's a lot of life changes all at once! Austin is a great city — more affordable, great food scene, and a growing tech community. The extra space will be wonderful for your growing family."},
]


def _build_noise_scenario() -> Dict[str, Any]:
    """Build the noise_filtering scenario with filler between each important fact."""
    turns: List[Dict[str, str]] = []
    # First important exchange (promotion)
    turns.extend(_noise_important[0:2])
    # 10 filler pairs
    for i in range(10):
        turns.extend(_FILLER_PAIRS[i % len(_FILLER_PAIRS)])
    # Second important exchange (baby)
    turns.extend(_noise_important[2:4])
    # 10 filler pairs
    for i in range(10):
        turns.extend(_FILLER_PAIRS[i % len(_FILLER_PAIRS)])
    # Third important exchange (relocation)
    turns.extend(_noise_important[4:6])
    return {
        "name": "noise_filtering",
        "turns": turns,
        "query": "What are the three most important things you know about me?",
        "ground_truth": "1) VP of Engineering at Stripe, 2) expecting first child in March, 3) relocating from SF to Austin",
        "category": "noise_filtering",
    }


_noise_scenario = _build_noise_scenario()

# ---------------------------------------------------------------------------
# Scenario 5: cross_session_persistence (Cross-session memory)
# ---------------------------------------------------------------------------
_cross_scenario: Dict[str, Any] = {
    "name": "cross_session_persistence",
    "turns": [
        {"role": "user", "content": "I've been spending my weekends building a compiler for a Lisp dialect I'm calling TinyLisp. Writing it in Rust — the borrow checker is brutal but I'm learning a ton."},
        {"role": "assistant", "content": "That's an awesome side project! A Lisp compiler in Rust is a great way to learn both language design and systems programming. How far along are you — do you have a parser and AST working yet?"},
    ],
    "query": "What side project am I working on and what language am I using for it?",
    "ground_truth": "Building a compiler for a Lisp dialect called TinyLisp, written in Rust",
    "category": "cross_session_persistence",
    "_cross_session": True,
}

# ---------------------------------------------------------------------------
# Exported list
# ---------------------------------------------------------------------------
SCENARIOS: List[Dict[str, Any]] = [
    _recall_scenario,
    _pref_scenario,
    _contra_scenario,
    _noise_scenario,
    _cross_scenario,
]
