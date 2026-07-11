"""Service namespace."""

from hmi_transcriber.services.alignment import align_transcript
from hmi_transcriber.services.media import (
    MediaProcessingError,
    analyze_wav,
    build_extract_audio_command,
    extract_audio,
    prepare_clean_audio,
    probe_media,
    validate_media,
)
from hmi_transcriber.services.runtime import detect_cpu_gpu_info, detect_ffmpeg_status
from hmi_transcriber.services.workspace import JobPaths, build_job_paths

__all__ = [
    "JobPaths",
    "MediaProcessingError",
    "align_transcript",
    "analyze_wav",
    "build_extract_audio_command",
    "build_job_paths",
    "detect_cpu_gpu_info",
    "detect_ffmpeg_status",
    "extract_audio",
    "prepare_clean_audio",
    "probe_media",
    "validate_media",
]
