from pathlib import Path

from hmi_transcriber.domain.asr import TranscriptionOptions
from hmi_transcriber.domain.diarization import DiarizationOptions
from hmi_transcriber.domain.transcript import TranscriptDocument, TranscriptSegment
from hmi_transcriber.providers.asr.mock import MockASRProvider
from hmi_transcriber.providers.diarization.mock import MockDiarizationProvider


def test_mock_contracts_support_a_minimal_review_ready_transcript() -> None:
    asr = MockASRProvider()
    diarization = MockDiarizationProvider()
    asr.load_model()

    asr_result = asr.transcribe(Path("study.wav"), TranscriptionOptions(language_mode="mixed"))
    diarization_result = diarization.diarize(
        Path("study.wav"),
        DiarizationOptions(expected_speakers=2),
    )

    transcript = TranscriptDocument(
        study_title="Pilot Study",
        segments=[
            TranscriptSegment(
                start_seconds=asr_result.segments[0].start_seconds,
                end_seconds=asr_result.segments[0].end_seconds,
                speaker_id=diarization_result.turns[0].speaker_id,
                speaker_name=diarization_result.turns[0].speaker_id,
                text=asr_result.segments[0].text,
                language=asr_result.segments[0].language,
                confidence=asr_result.segments[0].confidence,
            )
        ],
    )

    transcript.rename_speaker("SPEAKER_00", "Moderator")

    assert transcript.segments[0].speaker_name == "Moderator"
    assert transcript.segments[0].text.startswith("Hallo world")
