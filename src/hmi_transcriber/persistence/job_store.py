"""Filesystem persistence helpers."""

from __future__ import annotations

import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import TypeVar

from pydantic import BaseModel

from hmi_transcriber.config import AppConfig, apply_environment_overrides
from hmi_transcriber.domain.job import JobManifest, utc_now_iso
from hmi_transcriber.domain.transcript import TranscriptDocument

ModelT = TypeVar("ModelT", bound=BaseModel)


def atomic_write_text(path: Path, content: str) -> None:
    """Write text atomically."""

    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile("w", encoding="utf-8", delete=False, dir=path.parent) as handle:
        handle.write(content)
        temp_name = handle.name
    os.replace(temp_name, path)


def save_model(path: Path, model: BaseModel) -> None:
    """Persist a Pydantic model as JSON."""

    atomic_write_text(path, model.model_dump_json(indent=2))


def load_model(path: Path, model_type: type[ModelT]) -> ModelT:
    """Load a Pydantic model from JSON."""

    return model_type.model_validate_json(path.read_text(encoding="utf-8"))


def save_transcript(path: Path, document: TranscriptDocument) -> None:
    """Persist a transcript."""

    save_model(path, document)


def load_transcript(path: Path) -> TranscriptDocument:
    """Load a transcript."""

    return load_model(path, TranscriptDocument)


def save_manifest(path: Path, manifest: JobManifest) -> None:
    """Persist a job manifest."""

    manifest.updated_at = utc_now_iso()
    save_model(path, manifest)


def load_manifest(path: Path) -> JobManifest:
    """Load a job manifest."""

    return load_model(path, JobManifest)


def save_config(path: Path, config: AppConfig) -> None:
    """Persist app configuration."""

    atomic_write_text(path, config.model_dump_json(indent=2))


def load_config(path: Path) -> AppConfig:
    """Load app configuration, falling back to defaults if missing."""

    if not path.exists():
        return AppConfig()
    config = AppConfig.model_validate_json(path.read_text(encoding="utf-8"))
    return apply_environment_overrides(config)


def save_json_dict(path: Path, payload: dict[str, object]) -> None:
    """Persist an arbitrary JSON dictionary."""

    atomic_write_text(path, json.dumps(payload, indent=2, ensure_ascii=False))
