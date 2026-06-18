import re

from state.agent_state import (
    AgentState,
    TodoItem
)

from utils.retry_llm import (
    safe_llm_invoke
)


def replanner_node(
    state: AgentState
):
    """
    Create follow-up research tasks
    when reflection determines that
    information is insufficient.
    """

    if (
        state["reflection_decision"]
        != "NO"
    ):
        return {}

    prompt = f"""
You are an autonomous research planner.

Project Goal:
{state["user_request"]}

Reflection Feedback:
{state["reflection_reason"]}

Generate EXACTLY 5 follow-up research tasks.

Rules:

- Tasks must directly address the missing information.
- Use the reflection feedback to identify gaps.
- Tasks should be high-level research or analysis tasks.
- Do not generate duplicate tasks.
- Do not generate report-writing tasks.
- One task per line.
- Return ONLY the tasks.
"""

    response = safe_llm_invoke(
        prompt
    )

    tasks_text = response.content.strip()

    new_todos = []

    for line in tasks_text.split("\n"):

        task = line.strip()
        
        task = re.sub(
            r"^\d+\.\s*",
            "",
            task
        )

        task = re.sub(
            r"^[-*]\s*",
            "",
            task
        )

        if not task:
            continue

        new_todos.append(
            TodoItem(
                task=task,
                status="pending"
            )
        )

    existing_tasks = {
        todo.task.lower()
        for todo in state["todos"]
    }

    filtered_tasks = []

    for todo in new_todos:

        if (
            todo.task.lower()
            not in existing_tasks
        ):
            filtered_tasks.append(
                todo
            )

    updated_todos = (
        state["todos"]
        + filtered_tasks
    )

    print(
        f"\nReplanner created "
        f"{len(filtered_tasks)} "
        f"new tasks."
    )

    return {
        "todos": updated_todos,
        "replanned": True,
        "execution_count": 0
    }