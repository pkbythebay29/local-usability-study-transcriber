"""Diarization provider protocol."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from hmi_transcriber.domain.diarization import DiarizationOptions, DiarizationResult


class DiarizationProvider(Protocol):
    """Common interface for diarization providers."""

    @property
    def provider_id(self) -> str: ...

    def diarize(self, audio_path: Path, options: DiarizationOptions) -> DiarizationResult: ...
