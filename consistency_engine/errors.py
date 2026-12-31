"""Exception hierarchy. Every failure the engine raises on purpose is here."""


class ConsistencyError(Exception):
    """Base class for engine errors."""


class Unreachable(ConsistencyError):
    """A node could not be reached, or its reply was lost.

    The caller must not assume the operation did not happen.
    """


class QuorumNotMet(ConsistencyError):
    """Too few replicas answered. Partial writes are NOT rolled back."""

    def __init__(self, operation: str, got: int, need: int):
        super().__init__(f"{operation}: {got} replicas answered, {need} required")
        self.operation, self.got, self.need = operation, got, need


class SessionUnsatisfied(ConsistencyError):
    """No reachable replica is as fresh as what this session already saw."""


class CheckpointMoved(ConsistencyError):
    """Another ingestor advanced the checkpoint first."""


class SourceError(ConsistencyError):
    """The upstream feed failed."""

    def __init__(self, message: str, *, retryable: bool = True):
        super().__init__(message)
        self.retryable = retryable
