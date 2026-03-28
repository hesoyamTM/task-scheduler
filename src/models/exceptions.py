class TaskError(Exception):
    """Base exception for all task-related errors"""


class TaskValidationError(TaskError):
    """Raised when a task attribute fails validation"""


class TaskStatusTransitionError(TaskError):
    """Raised when a status transition is not permitted by the state machine"""
