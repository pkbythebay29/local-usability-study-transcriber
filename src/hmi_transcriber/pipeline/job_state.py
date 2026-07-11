"""Job state contracts for staged processing."""

from __future__ import annotations

from enum import StrEnum


class JobState(StrEnum):
    CREATED = "created"
    CONFIGURED = "configured"
    READY = "ready"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


ALLOWED_TRANSITIONS: dict[JobState, set[JobState]] = {
    JobState.CREATED: {JobState.CONFIGURED, JobState.CANCELLED},
    JobState.CONFIGURED: {JobState.READY, JobState.CANCELLED},
    JobState.READY: {JobState.COMPLETED, JobState.FAILED, JobState.CANCELLED},
    JobState.COMPLETED: set(),
    JobState.FAILED: set(),
    JobState.CANCELLED: set(),
}


def can_transition(current: JobState, new: JobState) -> bool:
    """Return True when a job state change is allowed."""

    return new in ALLOWED_TRANSITIONS[current]
