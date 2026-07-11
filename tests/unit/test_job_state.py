from hmi_transcriber.pipeline.job_state import JobState, can_transition


def test_job_state_allows_happy_path_transitions() -> None:
    assert can_transition(JobState.CREATED, JobState.CONFIGURED)
    assert can_transition(JobState.CONFIGURED, JobState.READY)
    assert can_transition(JobState.READY, JobState.COMPLETED)


def test_job_state_rejects_invalid_transitions() -> None:
    assert not can_transition(JobState.CREATED, JobState.COMPLETED)
    assert not can_transition(JobState.COMPLETED, JobState.READY)
