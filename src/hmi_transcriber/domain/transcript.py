"""Transcript domain models."""

from __future__ import annotations

from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TranscriptSegment(BaseModel):
    """A speaker-attributed transcript segment."""

    model_config = ConfigDict(extra="forbid")

    segment_id: UUID = Field(default_factory=uuid4)
    start_seconds: float = Field(ge=0)
    end_seconds: float = Field(ge=0)
    speaker_id: str
    speaker_name: str
    text: str
    language: str | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
    overlapping_speech: bool = False
    manually_edited: bool = False
    original_text: str | None = None
    excluded: bool = False
    warnings: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_range(self) -> TranscriptSegment:
        if self.end_seconds < self.start_seconds:
            raise ValueError("end_seconds cannot be earlier than start_seconds")
        return self

    def apply_manual_edit(self, new_text: str) -> None:
        """Preserve the automatic transcript while applying a manual correction."""

        if not self.manually_edited:
            self.original_text = self.text
        self.text = new_text
        self.manually_edited = True


class TranscriptDocument(BaseModel):
    """Validated collection of transcript segments."""

    model_config = ConfigDict(extra="forbid")

    study_title: str
    study_id: str | None = None
    recording_filename: str = ""
    duration_seconds: float = Field(default=0, ge=0)
    languages: list[str] = Field(default_factory=list)
    provider_id: str = ""
    model_name: str = ""
    segments: list[TranscriptSegment] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_segments(self) -> TranscriptDocument:
        seen_segment_ids: set[UUID] = set()
        previous_start = -1.0
        for segment in self.segments:
            if segment.segment_id in seen_segment_ids:
                raise ValueError("segment IDs must be unique")
            if segment.start_seconds < previous_start:
                raise ValueError("segments must remain chronologically sorted")
            seen_segment_ids.add(segment.segment_id)
            previous_start = segment.start_seconds
        return self

    def rename_speaker(self, speaker_id: str, speaker_name: str) -> None:
        """Rename a speaker across all matching segments."""

        for segment in self.segments:
            if segment.speaker_id == speaker_id:
                segment.speaker_name = speaker_name

    def speaker_names(self) -> dict[str, str]:
        """Return current speaker labels."""

        names: dict[str, str] = {}
        for segment in self.segments:
            names[segment.speaker_id] = segment.speaker_name
        return names
