"""Mock ASR provider for deterministic tests."""

from __future__ import annotations

from pathlib import Path

from hmi_transcriber.domain.asr import ASRResult, ASRSegment, ASRWord, TranscriptionOptions


class MockASRProvider:
    """Returns a stable transcription without loading any model files."""

    def __init__(self, model_name: str = "mock-small") -> None:
        self._loaded = False
        self._model_name = model_name

    @property
    def provider_id(self) -> str:
        return "mock"

    def is_available(self) -> bool:
        return True

    def load_model(self) -> None:
        self._loaded = True

    def transcribe(self, audio_path: Path, options: TranscriptionOptions) -> ASRResult:
        if not self._loaded:
            raise RuntimeError("MockASRProvider must be loaded before transcribe")

        language = None if options.language_mode == "auto" else options.language_mode
        greeting = (
            "Hallo world"
            if language in {None, "mixed"}
            else "Hallo"
            if language == "de"
            else "Hello"
        )

        return ASRResult(
            provider_id=self.provider_id,
            model_name=self._model_name,
            detected_language=language,
            duration_seconds=4.0,
            segments=[
                ASRSegment(
                    start_seconds=0.0,
                    end_seconds=4.0,
                    text=f"{greeting} from {audio_path.stem}",
                    language=language,
                    confidence=0.99,
                    words=[
                        ASRWord(
                            text=greeting,
                            start_seconds=0.0,
                            end_seconds=1.5,
                            confidence=0.99,
                        ),
                        ASRWord(
                            text="from",
                            start_seconds=1.5,
                            end_seconds=2.3,
                            confidence=0.98,
                        ),
                        ASRWord(
                            text=audio_path.stem,
                            start_seconds=2.3,
                            end_seconds=4.0,
                            confidence=0.97,
                        ),
                    ],
                )
            ],
            warnings=[],
        )

    def unload_model(self) -> None:
        self._loaded = False
