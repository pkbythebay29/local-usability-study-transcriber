"""Runtime diagnostics."""

from __future__ import annotations

import platform
import shutil


def detect_ffmpeg_status() -> dict[str, bool]:
    """Report FFmpeg and ffprobe availability."""

    return {
        "ffmpeg": shutil.which("ffmpeg") is not None,
        "ffprobe": shutil.which("ffprobe") is not None,
    }


def detect_cpu_gpu_info() -> dict[str, str]:
    """Return lightweight runtime information."""

    info = {
        "platform": platform.platform(),
        "processor": platform.processor() or "Unknown",
    }
    try:
        import torch  # type: ignore[import-not-found]

        info["cuda"] = "available" if torch.cuda.is_available() else "not available"
    except Exception:
        info["cuda"] = "unknown"
    return info
