from typing import Any
from dataclasses import dataclass
import uuid


@dataclass(slots=True)
class Task:
    """Task model"""

    id: uuid.UUID
    payload: dict[str, Any]

    def __str__(self):
        return f"Task(id={self.id}, payload={self.payload})"
