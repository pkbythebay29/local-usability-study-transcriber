from hmi_transcriber.domain.asr import ASRResult, ASRSegment, ASRWord
from hmi_transcriber.domain.diarization import DiarizationResult, SpeakerTurn
from hmi_transcriber.services.alignment import align_transcript


def test_alignment_assigns_words_to_matching_speaker() -> None:
    transcript = align_transcript(
        study_title="Study",
        study_id=None,
        recording_filename="sample.mp4",
        duration_seconds=5.0,
        asr_result=ASRResult(
            provider_id="mock",
            model_name="mock",
            detected_language="en",
            duration_seconds=5.0,
            segments=[
                ASRSegment(
                    start_seconds=0.0,
                    end_seconds=2.0,
                    text="hello there",
                    words=[
                        ASRWord(text="hello", start_seconds=0.0, end_seconds=0.8, confidence=0.9),
                        ASRWord(text="there", start_seconds=0.9, end_seconds=1.8, confidence=0.9),
                    ],
                )
            ],
            warnings=[],
        ),
        diarization_result=DiarizationResult(
            provider_id="simple",
            model_name="simple",
            turns=[
                SpeakerTurn(
                    start_seconds=0.0,
                    end_seconds=2.0,
                    speaker_id="SPEAKER_00",
                    confidence=0.9,
                )
            ],
            warnings=[],
        ),
    )

    assert transcript.segments[0].speaker_id == "SPEAKER_00"
    assert transcript.segments[0].text == "hello there"


def test_alignment_uses_unknown_when_no_turn_matches() -> None:
    transcript = align_transcript(
        study_title="Study",
        study_id=None,
        recording_filename="sample.mp4",
        duration_seconds=5.0,
        asr_result=ASRResult(
            provider_id="mock",
            model_name="mock",
            detected_language="en",
            duration_seconds=5.0,
            segments=[
                ASRSegment(
                    start_seconds=3.0,
                    end_seconds=4.0,
                    text="orphan",
                    words=[
                        ASRWord(text="orphan", start_seconds=3.0, end_seconds=4.0, confidence=0.9),
                    ],
                )
            ],
            warnings=[],
        ),
        diarization_result=DiarizationResult(
            provider_id="simple",
            model_name="simple",
            turns=[
                SpeakerTurn(
                    start_seconds=0.0,
                    end_seconds=1.0,
                    speaker_id="SPEAKER_00",
                    confidence=0.9,
                )
            ],
            warnings=[],
        ),
    )

    assert transcript.segments[0].speaker_id == "UNKNOWN"
