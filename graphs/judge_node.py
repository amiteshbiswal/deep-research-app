from state.agent_state import AgentState

from tools.delegate_tool import (
    delegate_to_agent
)


def judge_node(
    state: AgentState
):

    print(
        "\nDelegating to Judge Agent..."
    )

    evaluation = delegate_to_agent(
        "judge_agent",
        state["user_request"],
        state["final_report"]
    )

    return {
        "evaluation": evaluation
    }