"""Distributed Sports Data Consistency Engine.

Keeps several replicas of fast-changing sports data convergent under duplicate
delivery, reordering, message loss and network partitions. Standard library only.
"""
from .antientropy import SyncReport, sync_all, sync_pair
from .errors import (CheckpointMoved, ConsistencyError, QuorumNotMet,
                     SessionUnsatisfied, SourceError, Unreachable)
from .network import Network
from .quorum import Coordinator
from .record import Record, Version
from .replica import Outcome, Replica
from .session import Session

__version__ = "1.0.0"
__all__ = ["Record", "Version", "Replica", "Outcome", "Coordinator", "Session",
           "Network", "SyncReport", "sync_pair", "sync_all", "ConsistencyError",
           "QuorumNotMet", "SessionUnsatisfied", "Unreachable", "SourceError",
           "CheckpointMoved"]
