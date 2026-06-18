from agents.web_search_agent import (
    web_search_agent
)

from agents.report_agent import (
    report_agent
)

from agents.analysis_agent import (
    analysis_agent
)

from agents.judge_agent import (
    judge_agent
)


def delegate_to_agent(
    agent_name: str,
    *args
):
    """
    Delegate work to a specialized agent.
    """

    if (
        agent_name
        ==
        "web_search_agent"
    ):
        return web_search_agent(
            *args
        )

    if (
        agent_name
        ==
        "analysis_agent"
    ):
        return analysis_agent(
            *args
        )

    if (
        agent_name
        ==
        "report_agent"
    ):
        return report_agent(
            *args
        )

    if (
        agent_name
        ==
        "judge_agent"
    ):
        return judge_agent(
            *args
        )

    raise ValueError(
        f"Unknown agent: {agent_name}"
    )