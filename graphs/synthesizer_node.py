from state.agent_state import AgentState

from tools.delegate_tool import (
    delegate_to_agent
)


def synthesizer_node(state: AgentState):
    """
    Read all stored research notes and
    generate a final report.
    """

    files = state["files"]

    if not files:

        return {
            "final_report":
            "No research notes were available."
        }

    combined_notes = ""

    for filename, content in files.items():

        combined_notes += f"""

FILE: {filename}

{content}

{'=' * 80}

"""

    try:

        print(
            "\nDelegating to Report Agent..."
        )

        report = delegate_to_agent(
            "report_agent",
            state["user_request"],
            combined_notes
        )

    except Exception as e:

        report = f"""
Report generation failed.

Error:
{str(e)}
"""

    return {
        "final_report": report
    }