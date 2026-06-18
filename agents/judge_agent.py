from utils.retry_llm import (
    safe_llm_invoke
)


def judge_agent(
    user_request: str,
    final_report: str
):
    """
    Evaluate final report quality.
    """

    prompt = f"""
You are a senior research evaluator.

Original User Request:
{user_request}

Generated Report:
{final_report}

Evaluate the report on:

1. Completeness
2. Accuracy
3. Coverage
4. Clarity
5. Structure

Give a score from 1-10 for each.

Then provide:

FINAL SCORE: X/10

VERDICT:
Excellent
Good
Fair
Poor

Provide a short explanation.
"""

    response = safe_llm_invoke(
        prompt
    )

    return response.content