import pytest
from pydantic import ValidationError

from hmi_transcriber.config import ASRConfig, DiarizationProfileConfig


def test_asr_config_rejects_missing_active_profile() -> None:
    with pytest.raises(ValidationError):
        ASRConfig(active_profile="missing", profiles={})


def test_diarization_profile_rejects_invalid_speaker_bounds() -> None:
    with pytest.raises(ValidationError):
        DiarizationProfileConfig(min_speakers=3, max_speakers=2)
