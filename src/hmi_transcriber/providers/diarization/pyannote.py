"""Optional pyannote diarization provider."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

from hmi_transcriber.domain.diarization import DiarizationOptions, DiarizationResult, SpeakerTurn


class PyannoteDiarizationProvider:
    """Wrapper for pyannote when available locally."""

    def __init__(self, model_name: str = "pyannote/speaker-diarization") -> None:
        self._model_name = model_name
        self._pipeline: Any | None = None

    @property
    def provider_id(self) -> str:
        return "pyannote"

    def is_available(self) -> bool:
        return importlib.util.find_spec("pyannote.audio") is not None

    def load_model(self) -> None:
        from pyannote.audio import Pipeline  # type: ignore[import-not-found]

        self._pipeline = Pipeline.from_pretrained(self._model_name)

    def diarize(self, audio_path: Path, options: DiarizationOptions) -> DiarizationResult:
        if self._pipeline is None:
            raise RuntimeError("PyannoteDiarizationProvider must be loaded before diarize")

        diarization = self._pipeline(
            str(audio_path),
            min_speakers=options.min_speakers,
            max_speakers=options.max_speakers,
        )
        turns = [
            SpeakerTurn(
                start_seconds=float(turn.start),
                end_seconds=float(turn.end),
                speaker_id=str(speaker),
                confidence=None,
            )
            for turn, _, speaker in diarization.itertracks(yield_label=True)
        ]
        return DiarizationResult(
            provider_id=self.provider_id,
            model_name=self._model_name,
            turns=turns,
            warnings=[],
        )
