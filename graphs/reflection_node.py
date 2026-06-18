from state.agent_state import AgentState

from utils.retry_llm import (
    safe_llm_invoke
)


def reflection_node(
    state: AgentState
):
    """
    Evaluate whether enough information
    has been gathered to produce a
    high-quality report.
    """

    combined_notes = ""

    for filename, content in state["files"].items():

        combined_notes += f"""

FILE: {filename}

{content}

{'=' * 80}

"""

    prompt = f"""
You are a strict research quality evaluator.

Project Goal:
{state["user_request"]}

Research Notes:
{combined_notes}

Your job is to identify missing information.

Evaluate whether the collected research is sufficient
to fully satisfy the project goal.

Be STRICT.

Return DECISION: NO if:

- Important sections are missing.
- Major regions are not covered.
- Required comparisons are missing.
- Evidence is incomplete.
- Key topics from the project goal are absent.

Only return DECISION: YES if a professional-quality
report could be generated with no major gaps.

Answer EXACTLY in this format:

DECISION: YES

REASON: explanation

OR

DECISION: NO

REASON: explanation
"""

    response = safe_llm_invoke(
        prompt
    )

    text = response.content.strip()

    decision = "YES"

    reason = text

    if "DECISION: NO" in text.upper():

        decision = "NO"

    return {
        "reflection_decision": decision,
        "reflection_reason": reason
    }