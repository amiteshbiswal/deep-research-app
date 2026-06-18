from state.agent_state import AgentState


def should_continue(
    state: AgentState
):
    """
    Continue executing pending tasks.
    """

    if (
        state["execution_count"]
        >=
        state["max_iterations"]
    ):
        return "finished"

    for todo in state["todos"]:

        if todo.status == "pending":
            return "continue"

    return "finished"


def reflection_router(
    state: AgentState
):
    """
    Route reflection decision.
    """

    if (
        state["reflection_decision"]
        == "YES"
    ):
        return "accepted"

    return "replan"