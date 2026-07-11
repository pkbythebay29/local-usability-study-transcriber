"""ASR provider protocol."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from hmi_transcriber.domain.asr import ASRResult, TranscriptionOptions


class ASRProvider(Protocol):
    """Common interface for ASR providers."""

    @property
    def provider_id(self) -> str: ...

    def is_available(self) -> bool: ...

    def load_model(self) -> None: ...

    def transcribe(self, audio_path: Path, options: TranscriptionOptions) -> ASRResult: ...

    def unload_model(self) -> None: ...
