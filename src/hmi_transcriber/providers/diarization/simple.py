"""Heuristic local diarization provider."""

from __future__ import annotations

import wave
from pathlib import Path

from hmi_transcriber.domain.diarization import DiarizationOptions, DiarizationResult, SpeakerTurn


class SimpleDiarizationProvider:
    """Lightweight fallback diarization for local trials."""

    @property
    def provider_id(self) -> str:
        return "simple"

    def diarize(self, audio_path: Path, options: DiarizationOptions) -> DiarizationResult:
        with wave.open(str(audio_path), "rb") as wav_file:
            duration_seconds = wav_file.getnframes() / wav_file.getframerate()

        speaker_count = max(1, options.expected_speakers or options.max_speakers or 1)
        turns: list[SpeakerTurn] = []

        if speaker_count == 1:
            turns.append(
                SpeakerTurn(
                    start_seconds=0.0,
                    end_seconds=duration_seconds,
                    speaker_id="SPEAKER_00",
                    confidence=0.3,
                )
            )
            warnings = [
                "Simple diarization is using a single speaker fallback. "
                "Rename or reassign speakers during review."
            ]
        else:
            chunk_seconds = min(30.0, max(8.0, duration_seconds / speaker_count))
            start = 0.0
            speaker_index = 0
            while start < duration_seconds:
                end = min(duration_seconds, start + chunk_seconds)
                turns.append(
                    SpeakerTurn(
                        start_seconds=start,
                        end_seconds=end,
                        speaker_id=f"SPEAKER_{speaker_index:02d}",
                        confidence=0.2,
                    )
                )
                start = end
                speaker_index = (speaker_index + 1) % speaker_count
            warnings = [
                "Simple diarization is heuristic only and alternates speaker windows. "
                "Please review speaker assignments manually."
            ]

        return DiarizationResult(
            provider_id=self.provider_id,
            model_name="simple-timeline",
            turns=turns,
            warnings=warnings,
        )
