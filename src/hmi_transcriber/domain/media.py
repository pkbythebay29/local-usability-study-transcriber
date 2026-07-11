"""Media metadata models."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class MediaInfo(BaseModel):
    """Input media metadata from ffprobe."""

    model_config = ConfigDict(extra="forbid")

    filename: str
    duration_seconds: float = Field(ge=0)
    has_audio: bool
    has_video: bool
    audio_codec: str | None = None
    video_codec: str | None = None


class AudioAnalysis(BaseModel):
    """Basic extracted WAV characteristics."""

    model_config = ConfigDict(extra="forbid")

    sample_rate_hz: int = Field(ge=1)
    channels: int = Field(ge=1)
    sample_width_bytes: int = Field(ge=1)
    duration_seconds: float = Field(ge=0)
