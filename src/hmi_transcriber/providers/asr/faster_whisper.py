"""Direct local faster-whisper provider."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

from hmi_transcriber.domain.asr import ASRResult, ASRSegment, ASRWord, TranscriptionOptions


class FasterWhisperProvider:
    """ASR provider backed by faster-whisper when installed."""

    def __init__(
        self,
        model_name: str = "large-v3-turbo",
        model_path: Path | None = None,
        device: str = "auto",
        compute_type: str = "auto",
    ) -> None:
        self._model_name = model_name
        self._model_path = model_path
        self._device = device
        self._compute_type = compute_type
        self._model: Any | None = None

    @property
    def provider_id(self) -> str:
        return "faster-whisper"

    def is_available(self) -> bool:
        return importlib.util.find_spec("faster_whisper") is not None

    def load_model(self) -> None:
        from faster_whisper import WhisperModel  # type: ignore[import-untyped]

        model_reference = str(self._model_path) if self._model_path else self._model_name
        self._model = WhisperModel(
            model_reference,
            device=self._device,
            compute_type=self._compute_type,
            download_root=None,
        )

    def transcribe(self, audio_path: Path, options: TranscriptionOptions) -> ASRResult:
        if self._model is None:
            raise RuntimeError("FasterWhisperProvider must be loaded before transcribe")

        language = None if options.language_mode in {"auto", "mixed"} else options.language_mode
        segments_iter, info = self._model.transcribe(
            str(audio_path),
            language=language,
            word_timestamps=True,
        )

        segments: list[ASRSegment] = []
        for segment in segments_iter:
            words = [
                ASRWord(
                    text=word.word.strip(),
                    start_seconds=float(word.start),
                    end_seconds=float(word.end),
                    confidence=None if word.probability is None else float(word.probability),
                )
                for word in (segment.words or [])
            ]
            segments.append(
                ASRSegment(
                    start_seconds=float(segment.start),
                    end_seconds=float(segment.end),
                    text=segment.text.strip(),
                    language=info.language,
                    confidence=None
                    if info.language_probability is None
                    else float(info.language_probability),
                    words=words,
                )
            )

        return ASRResult(
            provider_id=self.provider_id,
            model_name=self._model_name,
            detected_language=info.language,
            duration_seconds=float(getattr(info, "duration", 0.0) or 0.0),
            segments=segments,
            warnings=[],
        )

    def unload_model(self) -> None:
        self._model = None
