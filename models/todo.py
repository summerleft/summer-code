from dataclasses import dataclass
from enum import Enum


class TodoStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


@dataclass
class Todo:
    id: int
    subject: str
    description: str
    status: TodoStatus = TodoStatus.PENDING
