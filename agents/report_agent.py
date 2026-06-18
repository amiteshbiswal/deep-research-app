from utils.retry_llm import (
    safe_llm_invoke
)


def report_agent(
    user_request: str,
    research_notes: str
) -> str:

    prompt = f"""
You are a professional report writer.

Project Goal:
{user_request}

Research Notes:
{research_notes}

Instructions:
- Create a polished report.
- Use clear headings.
- Include:
  1. Executive Summary
  2. Key Findings
  3. Analysis
  4. Future Outlook
  5. Conclusion
- Use only information from the notes.
- Do not invent facts.

Report:
"""

    response = safe_llm_invoke(
        prompt
    )

    return response.content