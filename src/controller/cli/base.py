from typing import Protocol, runtime_checkable


@runtime_checkable
class CLIBase(Protocol):
    """CLI base"""

    def run(self):
        """Run"""
        ...
