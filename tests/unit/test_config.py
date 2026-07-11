import pytest
from pydantic import ValidationError

from hmi_transcriber.config import AppConfig, ASRConfig, DiarizationProfileConfig


def test_asr_config_rejects_missing_active_profile() -> None:
    with pytest.raises(ValidationError):
        ASRConfig(active_profile="missing", profiles={})


def test_diarization_profile_rejects_invalid_speaker_bounds() -> None:
    with pytest.raises(ValidationError):
        DiarizationProfileConfig(min_speakers=3, max_speakers=2)


def test_app_config_uses_environment_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HMI_TRANSCRIBER_WORKSPACE_ROOT", "E:/docker/workspace")
    monkeypatch.setenv("HMI_TRANSCRIBER_MODEL_STORAGE_PATH", "E:/docker/models")
    monkeypatch.setenv("HMI_TRANSCRIBER_TEMP_ROOT", "E:/docker/temp")
    monkeypatch.setenv(
        "HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_PATH",
        "E:/docker/models/faster-whisper-large-v3-turbo",
    )
    monkeypatch.setenv("HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_NAME", "large-v3-turbo")

    config = AppConfig()

    assert config.workspace.workspace_root.as_posix().endswith("docker/workspace")
    assert config.workspace.model_storage_path.as_posix().endswith("docker/models")
    assert config.workspace.temp_root.as_posix().endswith("docker/temp")
    assert config.asr.profiles["default"].model_name == "large-v3-turbo"
    assert config.asr.profiles["default"].model_path is not None
    assert (
        config.asr.profiles["default"]
        .model_path.as_posix()
        .endswith("docker/models/faster-whisper-large-v3-turbo")
    )
