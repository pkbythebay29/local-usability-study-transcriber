"""PDF transcript export."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import A4  # type: ignore[import-untyped]
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet  # type: ignore[import-untyped]
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer  # type: ignore[import-untyped]

from hmi_transcriber.domain.timestamps import format_timestamp
from hmi_transcriber.domain.transcript import TranscriptDocument


def export_transcript_pdf(document: TranscriptDocument, output_path: Path) -> None:
    """Write a transcript document as a simple PDF."""

    styles = getSampleStyleSheet()
    body_style = ParagraphStyle(
        "TranscriptBody",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        spaceAfter=10,
    )

    story: list[object] = [
        Paragraph("HMI Usability Study Transcript", styles["Title"]),
        Spacer(1, 12),
        Paragraph(f"Study: {document.study_title}", styles["BodyText"]),
        Paragraph(f"Recording: {document.recording_filename}", styles["BodyText"]),
        Paragraph(
            "Disclaimer: This transcript was generated automatically and may contain errors.",
            styles["Italic"],
        ),
        Spacer(1, 12),
    ]

    for segment in document.segments:
        if segment.excluded:
            continue
        label = (
            f"[{format_timestamp(segment.start_seconds)} - "
            f"{format_timestamp(segment.end_seconds)}] {segment.speaker_name}"
        )
        story.append(Paragraph(label, styles["Heading4"]))
        story.append(Paragraph(segment.text.replace("\n", "<br/>"), body_style))

    doc = SimpleDocTemplate(str(output_path), pagesize=A4)
    doc.build(story)
