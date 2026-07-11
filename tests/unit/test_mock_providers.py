from pathlib import Path

from hmi_transcriber.domain.asr import ASRResult, TranscriptionOptions
from hmi_transcriber.domain.diarization import DiarizationOptions, DiarizationResult
from hmi_transcriber.providers.asr.base import ASRProvider
from hmi_transcriber.providers.asr.mock import MockASRProvider
from hmi_transcriber.providers.diarization.base import DiarizationProvider
from hmi_transcriber.providers.diarization.mock import MockDiarizationProvider


def test_mock_asr_provider_satisfies_protocol_and_returns_internal_schema() -> None:
    provider: ASRProvider = MockASRProvider()
    provider.load_model()

    result = provider.transcribe(Path("fixture.wav"), TranscriptionOptions(language_mode="mixed"))

    assert isinstance(result, ASRResult)
    assert result.provider_id == "mock"
    assert result.segments[0].words[0].text == "Hallo world"


def test_mock_diarization_provider_satisfies_protocol_and_returns_internal_schema() -> None:
    provider: DiarizationProvider = MockDiarizationProvider()

    result = provider.diarize(Path("fixture.wav"), DiarizationOptions(expected_speakers=2))

    assert isinstance(result, DiarizationResult)
    assert result.provider_id == "mock"
    assert [turn.speaker_id for turn in result.turns] == ["SPEAKER_00", "SPEAKER_01"]
