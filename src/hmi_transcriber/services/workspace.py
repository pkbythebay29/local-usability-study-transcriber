"""Workspace management helpers."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path


@dataclass(frozen=True)
class JobPaths:
    """Concrete filesystem paths for a job."""

    job_id: str
    job_dir: Path
    input_dir: Path
    audio_dir: Path
    outputs_dir: Path
    raw_dir: Path


def slugify(value: str) -> str:
    """Create a filesystem-safe slug."""

    normalized = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip()).strip("-").lower()
    return normalized or "job"


def build_job_paths(workspace_root: Path, study_title: str) -> JobPaths:
    """Create job directories for a study."""

    timestamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
    job_id = f"{timestamp}-{slugify(study_title)}"
    job_dir = workspace_root / job_id
    input_dir = job_dir / "input"
    audio_dir = job_dir / "audio"
    outputs_dir = job_dir / "outputs"
    raw_dir = job_dir / "raw"

    for path in (input_dir, audio_dir, outputs_dir, raw_dir):
        path.mkdir(parents=True, exist_ok=True)

    return JobPaths(
        job_id=job_id,
        job_dir=job_dir,
        input_dir=input_dir,
        audio_dir=audio_dir,
        outputs_dir=outputs_dir,
        raw_dir=raw_dir,
    )
