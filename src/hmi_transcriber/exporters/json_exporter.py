"""JSON transcript export."""

from __future__ import annotations

from pathlib import Path

from hmi_transcriber.domain.transcript import TranscriptDocument


def export_transcript_json(document: TranscriptDocument, output_path: Path) -> None:
    """Write a transcript document as JSON."""

    output_path.write_text(document.model_dump_json(indent=2), encoding="utf-8")
