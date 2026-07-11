"""Diarization domain models."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SpeakerTurn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(ge=0)
    speaker_id: str
    confidence: float | None = Field(default=None, ge=0, le=1)

    @model_validator(mode="after")
    def validate_range(self) -> SpeakerTurn:
        if self.end_seconds < self.start_seconds:
            raise ValueError("end_seconds cannot be earlier than start_seconds")
        return self


class DiarizationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider_id: str
    model_name: str
    turns: list[SpeakerTurn] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class DiarizationOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_speakers: int | None = Field(default=None, ge=1)
    min_speakers: int | None = Field(default=None, ge=1)
    max_speakers: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def validate_bounds(self) -> DiarizationOptions:
        if (
            self.min_speakers is not None
            and self.max_speakers is not None
            and self.min_speakers > self.max_speakers
        ):
            raise ValueError("min_speakers cannot exceed max_speakers")
        return self
