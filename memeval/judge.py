"""LLM-as-judge scoring using Claude."""

import json
import re
from anthropic import Anthropic

RUBRIC = """You are evaluating a memory system's response. Score it against the ground truth.

Scoring rubric:
- "exact_recall": Response captures ALL key facts from ground truth accurately
- "partial_recall": Response captures SOME but not all key facts, or is vaguely correct
- "wrong": Response is confident but factually incorrect given the ground truth
- "hallucinated": Response includes fabricated details not present in the conversation or ground truth

Respond with JSON only: {"score": "<one of the four scores>", "reasoning": "<1-2 sentence explanation>"}"""


def judge(query: str, response: str, ground_truth: str) -> dict:
    """Grade a memory system's response against ground truth.
    Returns: {"score": str, "reasoning": str}
    """
    client = Anthropic()
    msg = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=256,
        messages=[
            {
                "role": "user",
                "content": f"""Ground truth: {ground_truth}

System response: {response}

Original query: {query}

{RUBRIC}""",
            }
        ],
    )
    text = msg.content[0].text.strip()
    # Try to find JSON object directly via regex (handles code blocks, extra text)
    match = re.search(r'\{[^{}]*"score"[^{}]*\}', text)
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            pass
    # Fallback: try parsing the whole response
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"score": "error", "reasoning": f"Judge returned unparseable response: {text}"}
