from pathlib import Path

from hmi_transcriber.services.media import build_extract_audio_command


def test_ffmpeg_command_uses_argument_list_without_shell_fragments() -> None:
    command = build_extract_audio_command(Path("input.mp4"), Path("output.wav"))

    assert "-i" in command
    assert "shell=True" not in command
    assert command[-1] == "output.wav"
