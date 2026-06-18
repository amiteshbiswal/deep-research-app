from typing import List

from state.agent_state import TodoItem


def write_todos(tasks: List[str]) -> List[TodoItem]:
    """
    Convert task strings into structured TODO objects.
    """

    return [
        TodoItem(task=task)
        for task in tasks
    ]