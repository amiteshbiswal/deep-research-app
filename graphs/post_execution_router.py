from state.agent_state import AgentState


def post_execution_router(
    state: AgentState
):
    """
    Decide what happens after all currently
    executable tasks are finished.
    """

    if state.get(
        "replanned",
        False
    ):
        return "synthesizer"

    return "reflection"