from utils.retry_llm import (
    safe_llm_invoke
)


def analysis_agent(
    project_goal: str,
    task: str,
    research_notes: str
):
    """
    Perform evidence-based analysis
    using previously collected research.
    """

    prompt = f"""
You are a senior research analyst.

Project Goal:
{project_goal}

Current Task:
{task}

Available Research Notes:
{research_notes}

Instructions:
- Analyze ONLY the information provided.
- Identify patterns and trends.
- Highlight opportunities and risks.
- Draw conclusions from the evidence.
- Do not invent facts.
- If evidence is insufficient, explicitly state it.

Analytical Notes:
"""

    response = safe_llm_invoke(
        prompt
    )

    return response.content