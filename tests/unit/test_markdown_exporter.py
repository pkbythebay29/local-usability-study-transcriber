from pathlib import Path

from hmi_transcriber.domain.transcript import TranscriptDocument, TranscriptSegment
from hmi_transcriber.exporters.markdown_exporter import export_transcript_markdown


def test_markdown_export_contains_each_included_segment_once(tmp_path: Path) -> None:
    document = TranscriptDocument(
        study_title="HMI Study",
        recording_filename="study.mp4",
        duration_seconds=30.0,
        languages=["German", "English"],
        segments=[
            TranscriptSegment(
                start_seconds=0.0,
                end_seconds=5.0,
                speaker_id="SPEAKER_00",
                speaker_name="Moderator",
                text="Bitte beginnen Sie.",
            ),
            TranscriptSegment(
                start_seconds=5.0,
                end_seconds=10.0,
                speaker_id="SPEAKER_01",
                speaker_name="Participant",
                text="Okay.",
            ),
        ],
    )
    output_path = tmp_path / "transcript.md"

    export_transcript_markdown(document, output_path)

    content = output_path.read_text(encoding="utf-8")
    assert content.count("Bitte beginnen Sie.") == 1
    assert content.count("Okay.") == 1
