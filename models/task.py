from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List


class TaskStatus(str, Enum):
    BLOCKED = "blocked"
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


@dataclass
class Task:
    id: str
    subject: str
    description: str
    status: TaskStatus
    blocked_by: List[str] = field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.utcnow().isoformat()
        if not self.updated_at:
            self.updated_at = datetime.utcnow().isoformat()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "subject": self.subject,
            "description": self.description,
            "status": self.status.value if isinstance(self.status, TaskStatus) else self.status,
            "blocked_by": self.blocked_by,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        status = data.get("status")
        if isinstance(status, str):
            status = TaskStatus(status)
        return cls(
            id=data["id"],
            subject=data["subject"],
            description=data.get("description", ""),
            status=status,
            blocked_by=data.get("blocked_by", []),
            created_at=data.get("created_at", ""),
            updated_at=data.get("updated_at", ""),
        )
