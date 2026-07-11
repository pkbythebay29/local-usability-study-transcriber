import pytest
from pydantic import ValidationError

from hmi_transcriber.config import AppConfig, ASRConfig, DiarizationProfileConfig
from hmi_transcriber.providers.asr.ark_transformers import normalize_transformers_payload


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
    monkeypatch.setenv("HMI_TRANSCRIBER_DEFAULT_ASR_PROVIDER", "ark-asr-transformers")
    monkeypatch.setenv(
        "HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_PATH",
        "E:/docker/models/ARK-ASR-3B",
    )
    monkeypatch.setenv("HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_NAME", "AutoArk-AI/ARK-ASR-3B")

    config = AppConfig()

    assert config.workspace.workspace_root.as_posix().endswith("docker/workspace")
    assert config.workspace.model_storage_path.as_posix().endswith("docker/models")
    assert config.workspace.temp_root.as_posix().endswith("docker/temp")
    assert config.asr.profiles["default"].provider == "ark-asr-transformers"
    assert config.asr.profiles["default"].model_name == "AutoArk-AI/ARK-ASR-3B"
    assert config.asr.profiles["default"].model_path is not None
    assert config.asr.profiles["default"].model_path.as_posix().endswith("docker/models/ARK-ASR-3B")


def test_normalize_transformers_payload_uses_chunks_when_available() -> None:
    result = normalize_transformers_payload(
        payload={
            "text": "hello world",
            "chunks": [
                {"timestamp": (0.0, 1.5), "text": "hello"},
                {"timestamp": (1.5, 3.0), "text": "world"},
            ],
        },
        model_name="AutoArk-AI/ARK-ASR-3B",
        duration_seconds=3.0,
    )

    assert result.provider_id == "ark-asr-transformers"
    assert len(result.segments) == 2
    assert result.segments[0].text == "hello"
    assert result.segments[1].end_seconds == 3.0
