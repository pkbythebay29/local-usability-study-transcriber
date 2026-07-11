from uuid import uuid4

import pytest
from pydantic import ValidationError

from hmi_transcriber.domain.transcript import TranscriptDocument, TranscriptSegment


def test_transcript_segment_rejects_invalid_ranges() -> None:
    with pytest.raises(ValidationError):
        TranscriptSegment(
            start_seconds=5.0,
            end_seconds=4.0,
            speaker_id="SPEAKER_00",
            speaker_name="Moderator",
            text="Invalid",
        )


def test_transcript_document_requires_unique_segment_ids() -> None:
    segment_id = uuid4()
    first = TranscriptSegment(
        segment_id=segment_id,
        start_seconds=0.0,
        end_seconds=1.0,
        speaker_id="SPEAKER_00",
        speaker_name="Moderator",
        text="First",
    )
    second = TranscriptSegment(
        segment_id=segment_id,
        start_seconds=1.0,
        end_seconds=2.0,
        speaker_id="SPEAKER_01",
        speaker_name="Participant",
        text="Second",
    )

    with pytest.raises(ValidationError):
        TranscriptDocument(study_title="Study", segments=[first, second])


def test_rename_speaker_updates_all_matching_segments() -> None:
    first = TranscriptSegment(
        start_seconds=0.0,
        end_seconds=1.0,
        speaker_id="SPEAKER_00",
        speaker_name="SPEAKER_00",
        text="Hello",
    )
    second = TranscriptSegment(
        start_seconds=1.0,
        end_seconds=2.0,
        speaker_id="SPEAKER_00",
        speaker_name="SPEAKER_00",
        text="Again",
    )
    document = TranscriptDocument(study_title="Study", segments=[first, second])

    document.rename_speaker("SPEAKER_00", "Moderator")

    assert [segment.speaker_name for segment in document.segments] == ["Moderator", "Moderator"]


def test_manual_edit_preserves_original_text() -> None:
    segment = TranscriptSegment(
        start_seconds=0.0,
        end_seconds=1.0,
        speaker_id="SPEAKER_00",
        speaker_name="Moderator",
        text="Original",
    )

    segment.apply_manual_edit("Corrected")

    assert segment.text == "Corrected"
    assert segment.original_text == "Original"
    assert segment.manually_edited is True
