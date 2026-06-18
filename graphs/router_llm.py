def choose_agent(
    project_goal: str,
    task: str
) -> str:
    """
    Rule-based agent selection.

    WEB_SEARCH_AGENT is the default because
    most planner-generated tasks require
    gathering information first.

    ANALYSIS_AGENT is used only for tasks
    that explicitly focus on analysis,
    comparison, evaluation, or conclusions.
    """

    task_lower = task.lower()

    analysis_keywords = [
        "analyze",
        "analysis",
        "compare",
        "comparison",
        "evaluate",
        "evaluation",
        "assess",
        "assessment",
        "risk",
        "risks",
        "opportunity",
        "opportunities",
        "pattern",
        "patterns",
        "insight",
        "insights",
        "conclusion",
        "conclusions",
        "synthesize",
        "synthesis",
        "categorize",
        "categorization"
    ]

    # Only route to analysis if the task
    # is explicitly analytical.
    if any(
        keyword in task_lower
        for keyword in analysis_keywords
    ):
        return "ANALYSIS_AGENT"

    # Everything else defaults to research.
    return "WEB_SEARCH_AGENT"