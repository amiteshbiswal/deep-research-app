from typing import List, Optional, Dict
from typing_extensions import TypedDict
from pydantic import BaseModel


class TodoItem(BaseModel):
    task: str

    status: str = "pending"


class AgentState(TypedDict):
    user_request: str

    todos: List[TodoItem]

    current_task: Optional[str]

    files: Dict[str, str]

    execution_count: int

    max_iterations: int

    final_report: str

    evaluation: str

    reflection_decision: str

    reflection_reason: str

    reflection_cycles: int

    replanned: bool