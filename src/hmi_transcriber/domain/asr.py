"""ASR domain models."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TimestampedModel(BaseModel):
    """Shared timestamp validation."""

    model_config = ConfigDict(extra="forbid")

    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(ge=0)

    @model_validator(mode="after")
    def validate_range(self) -> TimestampedModel:
        if self.end_seconds < self.start_seconds:
            raise ValueError("end_seconds cannot be earlier than start_seconds")
        return self


class ASRWord(TimestampedModel):
    text: str
    confidence: float | None = Field(default=None, ge=0, le=1)


class ASRSegment(TimestampedModel):
    text: str
    language: str | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
    words: list[ASRWord] = Field(default_factory=list)


class ASRResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider_id: str
    model_name: str
    detected_language: str | None = None
    duration_seconds: float = Field(ge=0)
    segments: list[ASRSegment] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class TranscriptionOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    language_mode: str = "auto"
    expected_speakers: int | None = Field(default=None, ge=1)
    temperature: float = Field(default=0.0, ge=0, le=1)
