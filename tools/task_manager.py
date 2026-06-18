from typing import List, Optional

from state.agent_state import TodoItem


def get_next_pending_task(
    todos: List[TodoItem]
) -> Optional[TodoItem]:
    """
    Return the first pending task.
    """

    for todo in todos:

        if todo.status == "pending":
            return todo

    return None


def update_task_status(
    todos: List[TodoItem],
    task_name: str,
    status: str
) -> List[TodoItem]:
    """
    Update a task status.
    """

    for todo in todos:

        if todo.task == task_name:
            todo.status = status

    return todos


def mark_task_completed(
    todos: List[TodoItem],
    task_name: str
) -> List[TodoItem]:

    return update_task_status(
        todos,
        task_name,
        "completed"
    )


def mark_task_failed(
    todos: List[TodoItem],
    task_name: str
) -> List[TodoItem]:

    return update_task_status(
        todos,
        task_name,
        "failed"
    )


def mark_task_in_progress(
    todos: List[TodoItem],
    task_name: str
) -> List[TodoItem]:

    return update_task_status(
        todos,
        task_name,
        "in_progress"
    )