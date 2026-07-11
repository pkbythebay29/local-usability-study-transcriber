"""Job manifest models."""

from __future__ import annotations

from datetime import UTC, datetime

from pydantic import BaseModel, ConfigDict, Field


def utc_now_iso() -> str:
    """Return a stable UTC timestamp string."""

    return datetime.now(UTC).replace(microsecond=0).isoformat()


class JobArtifactPaths(BaseModel):
    """Paths to job outputs and intermediate artifacts."""

    model_config = ConfigDict(extra="forbid")

    input_video: str
    extracted_audio: str
    cleaned_audio: str
    transcript_json: str
    transcript_markdown: str
    transcript_pdf: str
    manifest_json: str
    raw_asr_json: str
    raw_diarization_json: str


class JobStageStatus(BaseModel):
    """Tracks pipeline stage execution."""

    model_config = ConfigDict(extra="forbid")

    name: str
    started_at: str
    completed_at: str | None = None
    warnings: list[str] = Field(default_factory=list)


class JobManifest(BaseModel):
    """Serializable job metadata."""

    model_config = ConfigDict(extra="forbid")

    job_id: str
    study_title: str
    study_id: str | None = None
    recording_filename: str
    asr_provider_id: str
    diarization_provider_id: str
    created_at: str = Field(default_factory=utc_now_iso)
    updated_at: str = Field(default_factory=utc_now_iso)
    status: str = "created"
    warnings: list[str] = Field(default_factory=list)
    artifacts: JobArtifactPaths
    stages: list[JobStageStatus] = Field(default_factory=list)
