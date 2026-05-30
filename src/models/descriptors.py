from typing import Any

from src.models.exceptions import TaskValidationError


class ValidatedString:
    """Data descriptor that validates string attributes"""

    __slots__ = ("_min_length", "_max_length", "_attr_name")

    def __init__(self, min_length: int = 1, max_length: int = 500):
        """Configure the inclusive length bounds enforced on assignment."""
        self._min_length = min_length
        self._max_length = max_length

    def __set_name__(self, owner: type, name: str) -> None:
        """Record the private attribute name used to store the value."""
        self._attr_name = f"_{name}"

    def __get__(self, obj: Any, objtype: type | None = None) -> str:
        """Return the stored string, or the descriptor itself on class access."""
        if obj is None:
            return self  # type: ignore[return-value]
        return getattr(obj, self._attr_name)

    def __set__(self, obj: Any, value: Any) -> None:
        """Validate that ``value`` is a string within bounds, then store it."""
        if not isinstance(value, str):
            raise TaskValidationError(
                f"{self._attr_name[1:]}: expected str, got {type(value).__name__}"
            )
        if len(value) < self._min_length:
            raise TaskValidationError(
                f"{self._attr_name[1:]}: length must be at least {self._min_length}"
            )
        if len(value) > self._max_length:
            raise TaskValidationError(
                f"{self._attr_name[1:]}: length must be at most {self._max_length}"
            )
        setattr(obj, self._attr_name, value)

    def __delete__(self, obj: Any) -> None:
        """Reject deletion of the validated attribute."""
        raise TaskValidationError(f"{self._attr_name[1:]} cannot be deleted")


class BoundedInteger:
    """Data descriptor that validates integer attributes within a closed range"""

    __slots__ = ("_min_value", "_max_value", "_attr_name")

    def __init__(self, min_value: int = 1, max_value: int = 5):
        """Configure the inclusive ``[min_value, max_value]`` range."""
        self._min_value = min_value
        self._max_value = max_value

    def __set_name__(self, owner: type, name: str) -> None:
        """Record the private attribute name used to store the value."""
        self._attr_name = f"_{name}"

    def __get__(self, obj: Any, objtype: type | None = None) -> int:
        """Return the stored integer, or the descriptor itself on class access."""
        if obj is None:
            return self  # type: ignore[return-value]
        return getattr(obj, self._attr_name)

    def __set__(self, obj: Any, value: Any) -> None:
        """Validate that ``value`` is an in-range, non-bool int, then store it."""
        if not isinstance(value, int) or isinstance(value, bool):
            raise TaskValidationError(
                f"{self._attr_name[1:]}: expected int, got {type(value).__name__}"
            )
        if value < self._min_value or value > self._max_value:
            raise TaskValidationError(
                f"{self._attr_name[1:]}: must be between {self._min_value} and {self._max_value}"
            )
        setattr(obj, self._attr_name, value)

    def __delete__(self, obj: Any) -> None:
        """Reject deletion of the validated attribute."""
        raise TaskValidationError(f"{self._attr_name[1:]} cannot be deleted")


class TaskInfoDescriptor:
    """Non-data descriptor that returns a summary of a task"""

    def __get__(self, obj: Any, objtype: type | None = None) -> str:
        """Return a human-readable one-line summary of the owning task."""
        if obj is None:
            return self  # type: ignore[return-value]
        return f"[{obj.status.value}] {obj.description} (priority={obj.priority}) (payload={obj.payload})"
