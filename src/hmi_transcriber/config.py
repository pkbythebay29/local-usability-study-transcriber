"""Application configuration schemas."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal, cast

from pydantic import BaseModel, ConfigDict, Field, model_validator

AsrProviderLiteral = Literal[
    "mock",
    "ark-asr-transformers",
    "faster-whisper",
    "openai-compatible-http",
]
DiarizationProviderLiteral = Literal["mock", "simple", "pyannote"]
DenoiseModeLiteral = Literal["off", "light", "industrial"]


def env_str(name: str, default: str) -> str:
    value = os.getenv(name)
    if value is None or not value.strip():
        return default
    return value.strip()


def env_optional_str(name: str) -> str | None:
    value = os.getenv(name)
    if value is None or not value.strip():
        return None
    return value.strip()


def env_path(name: str, default: str) -> Path:
    return Path(env_str(name, default))


def env_optional_path(name: str) -> Path | None:
    value = env_optional_str(name)
    return Path(value) if value is not None else None


def env_bool(name: str, default: bool) -> bool:
    value = env_optional_str(name)
    if value is None:
        return default
    return value.lower() in {"1", "true", "yes", "on"}


def default_data_root() -> Path:
    configured_root = env_optional_str("HMI_TRANSCRIBER_DATA_ROOT")
    if configured_root is not None:
        return Path(configured_root)
    return Path.home() / "hmi-transcriber-data"


def default_model_subdir() -> str:
    return env_str("HMI_TRANSCRIBER_MODEL_SUBDIR", "ARK-ASR-3B")


def default_model_storage_path() -> Path:
    return env_path(
        "HMI_TRANSCRIBER_MODEL_STORAGE_PATH",
        str(default_data_root() / "models"),
    )


def default_asr_model_path() -> Path | None:
    explicit_path = env_optional_path("HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_PATH")
    if explicit_path is not None:
        return explicit_path
    return default_model_storage_path() / default_model_subdir()


def default_asr_profile() -> ASRProfileConfig:
    provider = cast(
        AsrProviderLiteral,
        env_str("HMI_TRANSCRIBER_DEFAULT_ASR_PROVIDER", "ark-asr-transformers"),
    )
    return ASRProfileConfig(
        provider=provider,
        model_name=env_str("HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_NAME", "AutoArk-AI/ARK-ASR-3B"),
        model_path=default_asr_model_path(),
        device=env_str("HMI_TRANSCRIBER_DEFAULT_ASR_DEVICE", "auto"),
        compute_type=env_str("HMI_TRANSCRIBER_DEFAULT_ASR_COMPUTE_TYPE", "auto"),
        base_url=env_optional_str("HMI_TRANSCRIBER_DEFAULT_HTTP_BASE_URL"),
        transcription_path=env_str(
            "HMI_TRANSCRIBER_DEFAULT_HTTP_TRANSCRIPTION_PATH",
            "/v1/audio/transcriptions",
        ),
        timeout_seconds=int(env_str("HMI_TRANSCRIBER_DEFAULT_HTTP_TIMEOUT_SECONDS", "3600")),
        api_key_env=env_optional_str("HMI_TRANSCRIBER_DEFAULT_HTTP_API_KEY_ENV"),
    )


def default_diarization_profile() -> DiarizationProfileConfig:
    provider = cast(
        DiarizationProviderLiteral,
        env_str("HMI_TRANSCRIBER_DEFAULT_DIARIZATION_PROVIDER", "simple"),
    )
    return DiarizationProfileConfig(
        provider=provider,
        model_name=env_str(
            "HMI_TRANSCRIBER_DEFAULT_DIARIZATION_MODEL_NAME",
            "simple-timeline",
        ),
    )


class WorkspaceConfig(BaseModel):
    """Filesystem locations used by the application."""

    model_config = ConfigDict(extra="forbid")

    workspace_root: Path = Field(
        default_factory=lambda: env_path(
            "HMI_TRANSCRIBER_WORKSPACE_ROOT",
            str(default_data_root() / "workspace"),
        )
    )
    model_storage_path: Path = Field(default_factory=default_model_storage_path)
    temp_root: Path = Field(
        default_factory=lambda: env_path(
            "HMI_TRANSCRIBER_TEMP_ROOT",
            str(default_data_root() / "temp"),
        )
    )
    offline_mode: bool = Field(
        default_factory=lambda: env_bool("HMI_TRANSCRIBER_OFFLINE_MODE", True)
    )


class ASRProfileConfig(BaseModel):
    """Configures a single ASR profile."""

    model_config = ConfigDict(extra="forbid")

    provider: AsrProviderLiteral = "mock"
    model_name: str = "mock-small"
    model_path: Path | None = None
    device: str = "cpu"
    compute_type: str = "int8"
    base_url: str | None = None
    transcription_path: str = "/v1/audio/transcriptions"
    timeout_seconds: int = Field(default=3600, ge=1)
    api_key_env: str | None = None
    word_timestamps: bool = True


class ASRConfig(BaseModel):
    """Holds all ASR profiles and the active profile key."""

    model_config = ConfigDict(extra="forbid")

    active_profile: str = "default"
    profiles: dict[str, ASRProfileConfig] = Field(
        default_factory=lambda: {"default": default_asr_profile()}
    )

    @model_validator(mode="after")
    def validate_active_profile(self) -> ASRConfig:
        if self.active_profile not in self.profiles:
            raise ValueError("active_profile must reference a configured ASR profile")
        return self


class DiarizationProfileConfig(BaseModel):
    """Configures a single diarization profile."""

    model_config = ConfigDict(extra="forbid")

    provider: DiarizationProviderLiteral = "simple"
    model_name: str = "simple-timeline"
    min_speakers: int | None = Field(default=None, ge=1)
    max_speakers: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def validate_bounds(self) -> DiarizationProfileConfig:
        if (
            self.min_speakers is not None
            and self.max_speakers is not None
            and self.min_speakers > self.max_speakers
        ):
            raise ValueError("min_speakers cannot exceed max_speakers")
        return self


class DiarizationConfig(BaseModel):
    """Holds diarization profiles and the active profile key."""

    model_config = ConfigDict(extra="forbid")

    active_profile: str = "default"
    profiles: dict[str, DiarizationProfileConfig] = Field(
        default_factory=lambda: {"default": default_diarization_profile()}
    )

    @model_validator(mode="after")
    def validate_active_profile(self) -> DiarizationConfig:
        if self.active_profile not in self.profiles:
            raise ValueError("active_profile must reference a configured diarization profile")
        return self


class DenoiseConfig(BaseModel):
    """Configures lightweight denoise behavior."""

    model_config = ConfigDict(extra="forbid")

    default_mode: DenoiseModeLiteral = Field(
        default_factory=lambda: cast(
            DenoiseModeLiteral,
            env_str("HMI_TRANSCRIBER_DEFAULT_DENOISE_MODE", "off"),
        )
    )


class AppConfig(BaseModel):
    """Top-level application configuration."""

    model_config = ConfigDict(extra="forbid")

    workspace: WorkspaceConfig = Field(default_factory=WorkspaceConfig)
    asr: ASRConfig = Field(default_factory=ASRConfig)
    diarization: DiarizationConfig = Field(default_factory=DiarizationConfig)
    denoise: DenoiseConfig = Field(default_factory=DenoiseConfig)


def apply_environment_overrides(config: AppConfig) -> AppConfig:
    if env_optional_str("HMI_TRANSCRIBER_DATA_ROOT") or env_optional_str(
        "HMI_TRANSCRIBER_WORKSPACE_ROOT"
    ):
        config.workspace.workspace_root = env_path(
            "HMI_TRANSCRIBER_WORKSPACE_ROOT",
            str(default_data_root() / "workspace"),
        )
    if env_optional_str("HMI_TRANSCRIBER_DATA_ROOT") or env_optional_str(
        "HMI_TRANSCRIBER_MODEL_STORAGE_PATH"
    ):
        config.workspace.model_storage_path = default_model_storage_path()
    if env_optional_str("HMI_TRANSCRIBER_DATA_ROOT") or env_optional_str(
        "HMI_TRANSCRIBER_TEMP_ROOT"
    ):
        config.workspace.temp_root = env_path(
            "HMI_TRANSCRIBER_TEMP_ROOT",
            str(default_data_root() / "temp"),
        )
    if env_optional_str("HMI_TRANSCRIBER_OFFLINE_MODE") is not None:
        config.workspace.offline_mode = env_bool("HMI_TRANSCRIBER_OFFLINE_MODE", True)

    active_profile = config.asr.profiles[config.asr.active_profile]
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_ASR_PROVIDER") is not None:
        active_profile.provider = cast(
            AsrProviderLiteral,
            env_str("HMI_TRANSCRIBER_DEFAULT_ASR_PROVIDER", active_profile.provider),
        )
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_NAME") is not None:
        active_profile.model_name = env_str(
            "HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_NAME",
            active_profile.model_name,
        )
    if (
        env_optional_str("HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_PATH") is not None
        or env_optional_str("HMI_TRANSCRIBER_MODEL_SUBDIR") is not None
        or env_optional_str("HMI_TRANSCRIBER_DATA_ROOT") is not None
        or env_optional_str("HMI_TRANSCRIBER_MODEL_STORAGE_PATH") is not None
    ):
        active_profile.model_path = default_asr_model_path()
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_ASR_DEVICE") is not None:
        active_profile.device = env_str("HMI_TRANSCRIBER_DEFAULT_ASR_DEVICE", active_profile.device)
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_ASR_COMPUTE_TYPE") is not None:
        active_profile.compute_type = env_str(
            "HMI_TRANSCRIBER_DEFAULT_ASR_COMPUTE_TYPE",
            active_profile.compute_type,
        )
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_HTTP_BASE_URL") is not None:
        active_profile.base_url = env_optional_str("HMI_TRANSCRIBER_DEFAULT_HTTP_BASE_URL")
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_HTTP_TRANSCRIPTION_PATH") is not None:
        active_profile.transcription_path = env_str(
            "HMI_TRANSCRIBER_DEFAULT_HTTP_TRANSCRIPTION_PATH",
            active_profile.transcription_path,
        )
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_HTTP_TIMEOUT_SECONDS") is not None:
        active_profile.timeout_seconds = int(
            env_str(
                "HMI_TRANSCRIBER_DEFAULT_HTTP_TIMEOUT_SECONDS",
                str(active_profile.timeout_seconds),
            )
        )
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_HTTP_API_KEY_ENV") is not None:
        active_profile.api_key_env = env_optional_str("HMI_TRANSCRIBER_DEFAULT_HTTP_API_KEY_ENV")

    active_diarization = config.diarization.profiles[config.diarization.active_profile]
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_DIARIZATION_PROVIDER") is not None:
        active_diarization.provider = cast(
            DiarizationProviderLiteral,
            env_str("HMI_TRANSCRIBER_DEFAULT_DIARIZATION_PROVIDER", active_diarization.provider),
        )
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_DIARIZATION_MODEL_NAME") is not None:
        active_diarization.model_name = env_str(
            "HMI_TRANSCRIBER_DEFAULT_DIARIZATION_MODEL_NAME",
            active_diarization.model_name,
        )
    if env_optional_str("HMI_TRANSCRIBER_DEFAULT_DENOISE_MODE") is not None:
        config.denoise.default_mode = cast(
            DenoiseModeLiteral,
            env_str("HMI_TRANSCRIBER_DEFAULT_DENOISE_MODE", config.denoise.default_mode),
        )

    return config
