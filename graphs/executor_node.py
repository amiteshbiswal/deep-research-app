from state.agent_state import AgentState
from utils.retry_groq import (
    safe_groq_invoke
)
import re

from tools.filesystem.write_file_tool import write_file

from tools.delegate_tool import (
    delegate_to_agent
)

from graphs.router_llm import (
    choose_agent
)

from tools.task_manager import (
    get_next_pending_task,
    mark_task_completed,
    mark_task_failed,
    mark_task_in_progress
)


def executor_node(state: AgentState):

    next_task = get_next_pending_task(
        state["todos"]
    )

    if not next_task:
        return {}

    print(
        f"\nExecuting: {next_task.task}"
    )

    # Mark task as running
    mark_task_in_progress(
        state["todos"],
        next_task.task
    )

    prompt = f"""
You are a research assistant working on a larger project.

Project Goal:
{state["user_request"]}

Current Task:
{next_task.task}

Instructions:
- Complete ONLY the current task.
- Use the project goal as context.
- Produce concise research notes.
- Do not ask the user for more information.
- Assume the project goal contains all necessary context.

Research Notes:
"""

    try:

        selected_agent = choose_agent(
            state["user_request"],
            next_task.task
        )

        print(
            f"Supervisor selected: {selected_agent}"
        )

        if (
            selected_agent
            ==
            "WEB_SEARCH_AGENT"
        ):

            print(
                "Delegating to Web Search Agent..."
            )

            content = delegate_to_agent(
                "web_search_agent",
                state["user_request"],
                next_task.task
            )

        elif (
            selected_agent
            ==
            "ANALYSIS_AGENT"
        ):

            print(
                "Delegating to Analysis Agent..."
            )

            # Collect all previously generated notes
            research_notes = ""

            for filename, file_content in state["files"].items():

                research_notes += f"""

FILE: {filename}

{file_content}

{'=' * 60}

"""

            content = delegate_to_agent(
                "analysis_agent",
                state["user_request"],
                next_task.task,
                research_notes
            )

        else:

            print(
                "Executing directly..."
            )

            response = safe_groq_invoke(
                prompt
            )

            content = response.content

    except Exception as e:
        if (
            str(e)
            ==
            "ALL_LLM_PROVIDERS_EXHAUSTED"
        ):
            raise

        content = f"""
Task execution failed.

Error:
{str(e)}
"""

    files = state["files"].copy()

    filename = next_task.task.lower()

    filename = re.sub(
        r"[^a-z0-9\s]",
        "",
        filename
    )

    filename = "_".join(
        filename.split()[:5]
    )

    filename += ".md"

    files = write_file(
        files,
        filename,
        content
    )

    if "Task execution failed" in content:

        updated_todos = mark_task_failed(
            state["todos"],
            next_task.task
        )

    else:

        updated_todos = mark_task_completed(
            state["todos"],
            next_task.task
        )

    count = (
        state["execution_count"]
        + 1
    )

    return {
        "current_task": next_task.task,
        "todos": updated_todos,
        "files": files,
        "execution_count": count
    }