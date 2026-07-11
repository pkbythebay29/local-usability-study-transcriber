"""Diarization providers."""

from hmi_transcriber.providers.diarization.base import DiarizationProvider
from hmi_transcriber.providers.diarization.mock import MockDiarizationProvider

__all__ = ["DiarizationProvider", "MockDiarizationProvider"]
