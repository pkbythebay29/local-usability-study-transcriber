"""Application configuration schemas."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class WorkspaceConfig(BaseModel):
    """Filesystem locations used by the application."""

    model_config = ConfigDict(extra="forbid")

    workspace_root: Path = Path("E:/speech-to-text-local/workspace")
    model_storage_path: Path = Path("E:/Models/hmi-transcriber")
    temp_root: Path = Path("E:/Cache/speech-to-text-local")
    offline_mode: bool = True


class ASRProfileConfig(BaseModel):
    """Configures a single ASR profile."""

    model_config = ConfigDict(extra="forbid")

    provider: Literal["mock", "faster-whisper", "openai-compatible-http"] = "mock"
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
        default_factory=lambda: {
            "default": ASRProfileConfig(
                provider="faster-whisper",
                model_name="large-v3-turbo",
                device="auto",
                compute_type="auto",
            )
        }
    )

    @model_validator(mode="after")
    def validate_active_profile(self) -> ASRConfig:
        if self.active_profile not in self.profiles:
            raise ValueError("active_profile must reference a configured ASR profile")
        return self


class DiarizationProfileConfig(BaseModel):
    """Configures a single diarization profile."""

    model_config = ConfigDict(extra="forbid")

    provider: Literal["mock", "simple", "pyannote"] = "simple"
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
        default_factory=lambda: {
            "default": DiarizationProfileConfig(provider="simple", model_name="simple-timeline")
        }
    )

    @model_validator(mode="after")
    def validate_active_profile(self) -> DiarizationConfig:
        if self.active_profile not in self.profiles:
            raise ValueError("active_profile must reference a configured diarization profile")
        return self


class DenoiseConfig(BaseModel):
    """Configures lightweight denoise behavior."""

    model_config = ConfigDict(extra="forbid")

    default_mode: Literal["off", "light", "industrial"] = "off"


class AppConfig(BaseModel):
    """Top-level application configuration."""

    model_config = ConfigDict(extra="forbid")

    workspace: WorkspaceConfig = Field(default_factory=WorkspaceConfig)
    asr: ASRConfig = Field(default_factory=ASRConfig)
    diarization: DiarizationConfig = Field(default_factory=DiarizationConfig)
    denoise: DenoiseConfig = Field(default_factory=DenoiseConfig)
