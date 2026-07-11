"""Media probing and extraction helpers."""

from __future__ import annotations

import json
import shutil
import subprocess  # nosec B404
import wave
from pathlib import Path

from hmi_transcriber.domain.media import AudioAnalysis, MediaInfo


class MediaProcessingError(RuntimeError):
    """Raised when media validation or FFmpeg processing fails."""


def require_binary(binary_name: str) -> str:
    """Resolve a required binary from PATH."""

    resolved = shutil.which(binary_name)
    if resolved is None:
        raise MediaProcessingError(f"Required binary not found: {binary_name}")
    return resolved


def run_command(command: list[str]) -> subprocess.CompletedProcess[str]:
    """Run a subprocess command without a shell."""

    return subprocess.run(  # nosec B603
        command,
        check=False,
        capture_output=True,
        text=True,
        shell=False,
    )


def probe_media(input_path: Path) -> MediaInfo:
    """Inspect input media with ffprobe."""

    ffprobe = require_binary("ffprobe")
    result = run_command(
        [
            ffprobe,
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_streams",
            "-show_format",
            str(input_path),
        ]
    )
    if result.returncode != 0:
        raise MediaProcessingError(result.stderr.strip() or "ffprobe failed")

    payload = json.loads(result.stdout)
    streams = payload.get("streams", [])
    audio_stream = next((stream for stream in streams if stream.get("codec_type") == "audio"), None)
    video_stream = next((stream for stream in streams if stream.get("codec_type") == "video"), None)
    duration_seconds = float(payload.get("format", {}).get("duration", 0.0))

    return MediaInfo(
        filename=input_path.name,
        duration_seconds=duration_seconds,
        has_audio=audio_stream is not None,
        has_video=video_stream is not None,
        audio_codec=None if audio_stream is None else str(audio_stream.get("codec_name")),
        video_codec=None if video_stream is None else str(video_stream.get("codec_name")),
    )


def validate_media(input_path: Path) -> MediaInfo:
    """Validate a media file for the transcription pipeline."""

    media_info = probe_media(input_path)
    if not media_info.has_audio:
        raise MediaProcessingError("The selected recording does not contain an audio stream.")
    if media_info.duration_seconds <= 0:
        raise MediaProcessingError("The selected recording has an invalid duration.")
    return media_info


def build_extract_audio_command(input_path: Path, output_path: Path) -> list[str]:
    """Build the FFmpeg command for mono 16 kHz WAV extraction."""

    ffmpeg = require_binary("ffmpeg")
    return [
        ffmpeg,
        "-y",
        "-i",
        str(input_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-c:a",
        "pcm_s16le",
        str(output_path),
    ]


def extract_audio(input_path: Path, output_path: Path) -> None:
    """Extract WAV audio from an input video."""

    result = run_command(build_extract_audio_command(input_path, output_path))
    if result.returncode != 0:
        raise MediaProcessingError(result.stderr.strip() or "ffmpeg audio extraction failed")


def analyze_wav(audio_path: Path) -> AudioAnalysis:
    """Inspect extracted WAV audio using the stdlib wave reader."""

    with wave.open(str(audio_path), "rb") as wav_file:
        frame_rate = wav_file.getframerate()
        channels = wav_file.getnchannels()
        sample_width = wav_file.getsampwidth()
        frame_count = wav_file.getnframes()

    duration_seconds = frame_count / frame_rate if frame_rate else 0.0
    return AudioAnalysis(
        sample_rate_hz=frame_rate,
        channels=channels,
        sample_width_bytes=sample_width,
        duration_seconds=duration_seconds,
    )


def prepare_clean_audio(
    original_audio: Path, cleaned_audio: Path, mode: str
) -> tuple[Path, list[str]]:
    """Provide a lightweight denoise fallback by copying the original audio."""

    warnings: list[str] = []
    if mode != "off":
        warnings.append(
            "Audio cleaning is currently a passthrough copy in the MVP build; "
            "the original extraction is preserved."
        )
    shutil.copyfile(original_audio, cleaned_audio)
    return cleaned_audio, warnings
