from typing import Any, Generator, Protocol, runtime_checkable

from src.runtime.future import Future


@runtime_checkable
class CLIBase(Protocol):
    """Protocol for a CLI presenter that can be driven by the runtime."""

    def run(self) -> Generator[Future, Any, None]:
        """Run the CLI as a coroutine, yielding to the scheduler while it works."""
        ...
