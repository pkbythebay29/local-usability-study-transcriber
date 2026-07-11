"""Mock diarization provider for deterministic tests."""

from __future__ import annotations

from pathlib import Path

from hmi_transcriber.domain.diarization import DiarizationOptions, DiarizationResult, SpeakerTurn


class MockDiarizationProvider:
    """Produces stable speaker turns without any model dependency."""

    @property
    def provider_id(self) -> str:
        return "mock"

    def diarize(self, audio_path: Path, options: DiarizationOptions) -> DiarizationResult:
        speaker_count = options.expected_speakers or options.min_speakers or 2
        turns = [
            SpeakerTurn(
                start_seconds=0.0,
                end_seconds=2.0,
                speaker_id="SPEAKER_00",
                confidence=0.95,
            ),
            SpeakerTurn(
                start_seconds=2.0,
                end_seconds=4.0,
                speaker_id="SPEAKER_01" if speaker_count > 1 else "SPEAKER_00",
                confidence=0.96,
            ),
        ]
        return DiarizationResult(
            provider_id=self.provider_id,
            model_name=f"mock-{audio_path.stem}",
            turns=turns,
            warnings=[],
        )
