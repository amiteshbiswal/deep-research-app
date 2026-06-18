from state.agent_state import AgentState

from utils.retry_llm import (
    safe_llm_invoke
)

from tools.todo_tool import (
    write_todos
)

from graphs.executor_node import (
    executor_node
)

import re


def planner_node(
    state: AgentState
):
    """
    Break a complex user request
    into a small set of high-level tasks.
    """

    if state["todos"]:
        return {}

    user_request = state[
        "user_request"
    ]

    prompt = f"""
You are an expert autonomous research planner.

IMPORTANT:

Generate EXACTLY 7 tasks.

Rules:

- Create high-level research tasks.
- Each task should cover a major area.
- Combine related work into a single task.
- Do NOT create country-by-country micro tasks.
- Do NOT create report-writing tasks.
- Do NOT create outline, draft, review,
  or report-generation tasks.
- Focus only on gathering and analyzing information.
- Do NOT create more than 7 tasks.
- Do NOT create fewer than 7 tasks.
- The report agent will generate the final report.

You can ONLY create tasks that can be completed using:

- Web research
- Information analysis
- Summarization

DO NOT create tasks that require:

- Interviews
- Surveys
- Human interaction
- Physical experiments
- Data collection from people
- Access to private information

Generate only executable tasks.

User Request:
{user_request}

Return ONLY the task list.

One task per line.

Example:

Research global regulatory landscape for AI in healthcare

Analyze legal frameworks across major regions

Compare regulatory bodies and governance approaches

Analyze ethical and privacy requirements

Research market adoption and industry trends

Collect real-world healthcare AI case studies

Develop future outlook and policy recommendations
"""

    try:

        response = safe_llm_invoke(
            prompt
        )

        planner_output = (
            response.content
        )

    except Exception as e:

        print(
            "\nPlanner LLM failed."
        )

        print(str(e))

        planner_output = """
Research global regulatory landscape for AI in healthcare
Analyze legal frameworks across major regions
Compare regulatory bodies and governance approaches
Analyze ethical and privacy requirements
Research market adoption and industry trends
Collect real-world healthcare AI case studies
Develop future outlook and policy recommendations
"""

    tasks = []

    for line in planner_output.split(
        "\n"
    ):

        line = line.strip()

        if not line:
            continue

        line = re.sub(
            r"^\d+\.\s*",
            "",
            line
        )

        line = re.sub(
            r"^[-*]\s*",
            "",
            line
        )

        if line:
            tasks.append(line)

    # HARD SAFETY LIMIT
    tasks = tasks[:7]

    print(
        f"\nPlanner generated "
        f"{len(tasks)} tasks."
    )

    todos = write_todos(
        tasks
    )

    return {
        "todos": todos
    }


from langgraph.graph import (
    StateGraph,
    START,
    END
)

from graphs.reflection_node import (
    reflection_node
)

from graphs.replanner_node import (
    replanner_node
)

from graphs.router import (
    should_continue,
    reflection_router
)

from graphs.post_execution_router import (
    post_execution_router
)

from graphs.synthesizer_node import (
    synthesizer_node
)

from graphs.judge_node import (
    judge_node
)


builder = StateGraph(
    AgentState
)

builder.add_node(
    "planner",
    planner_node
)

builder.add_node(
    "executor",
    executor_node
)

builder.add_node(
    "reflection",
    reflection_node
)

builder.add_node(
    "replanner",
    replanner_node
)

builder.add_node(
    "synthesizer",
    synthesizer_node
)

builder.add_node(
    "judge",
    judge_node
)

builder.add_node(
    "post_execution_router",
    lambda state: state
)

builder.add_edge(
    START,
    "planner"
)

builder.add_edge(
    "planner",
    "executor"
)

builder.add_conditional_edges(
    "executor",
    should_continue,
    {
        "continue": "executor",
        "finished": "post_execution_router"
    }
)

builder.add_conditional_edges(
    "post_execution_router",
    post_execution_router,
    {
        "reflection": "reflection",
        "synthesizer": "synthesizer"
    }
)

builder.add_conditional_edges(
    "reflection",
    reflection_router,
    {
        "accepted": "synthesizer",
        "replan": "replanner"
    }
)

builder.add_edge(
    "replanner",
    "executor"
)

builder.add_edge(
    "synthesizer",
    "judge"
)

builder.add_edge(
    "judge",
    END
)

planner_graph = (
    builder.compile()
)