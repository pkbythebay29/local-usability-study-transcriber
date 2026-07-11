from hmi_transcriber.config import AppConfig


def test_app_config_roundtrip_preserves_active_profiles() -> None:
    config = AppConfig()

    reloaded = AppConfig.model_validate(config.model_dump(mode="python"))

    assert reloaded.asr.active_profile == "default"
    assert reloaded.diarization.active_profile == "default"
