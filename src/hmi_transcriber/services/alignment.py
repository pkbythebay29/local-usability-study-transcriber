"""Speaker alignment service."""

from __future__ import annotations

from dataclasses import dataclass

from hmi_transcriber.domain.asr import ASRResult, ASRWord
from hmi_transcriber.domain.diarization import DiarizationResult, SpeakerTurn
from hmi_transcriber.domain.transcript import TranscriptDocument, TranscriptSegment

UNKNOWN_SPEAKER_ID = "UNKNOWN"
UNKNOWN_SPEAKER_NAME = "Unknown"


@dataclass(frozen=True)
class AlignedWord:
    """Intermediate aligned word representation."""

    word: ASRWord
    speaker_id: str
    overlap_seconds: float


def overlap_duration(word: ASRWord, turn: SpeakerTurn) -> float:
    """Compute overlap between a word interval and a speaker turn."""

    start = max(word.start_seconds, turn.start_seconds)
    end = min(word.end_seconds, turn.end_seconds)
    return max(0.0, end - start)


def assign_words_to_speakers(
    words: list[ASRWord],
    turns: list[SpeakerTurn],
    tolerance_seconds: float = 0.5,
) -> list[AlignedWord]:
    """Assign each word to the speaker turn with the best overlap."""

    aligned: list[AlignedWord] = []
    turn_index = 0

    for word in words:
        while (
            turn_index < len(turns)
            and turns[turn_index].end_seconds < word.start_seconds - tolerance_seconds
        ):
            turn_index += 1

        best_speaker_id = UNKNOWN_SPEAKER_ID
        best_overlap = 0.0
        probe_index = turn_index
        midpoint = (word.start_seconds + word.end_seconds) / 2

        while (
            probe_index < len(turns)
            and turns[probe_index].start_seconds <= word.end_seconds + tolerance_seconds
        ):
            turn = turns[probe_index]
            current_overlap = overlap_duration(word, turn)
            if current_overlap > best_overlap:
                best_overlap = current_overlap
                best_speaker_id = turn.speaker_id
            elif current_overlap == 0 and turn.start_seconds <= midpoint <= turn.end_seconds:
                best_speaker_id = turn.speaker_id
            probe_index += 1

        aligned.append(
            AlignedWord(
                word=word,
                speaker_id=best_speaker_id,
                overlap_seconds=best_overlap,
            )
        )

    return aligned


def build_transcript_segments(
    aligned_words: list[AlignedWord],
    language: str | None,
    max_silence_seconds: float = 1.2,
    max_segment_duration: float = 30.0,
) -> list[TranscriptSegment]:
    """Aggregate aligned words into transcript segments."""

    if not aligned_words:
        return []

    segments: list[TranscriptSegment] = []
    current_words: list[AlignedWord] = [aligned_words[0]]

    def flush_segment(words_buffer: list[AlignedWord]) -> None:
        if not words_buffer:
            return
        speaker_id = words_buffer[0].speaker_id
        speaker_name = UNKNOWN_SPEAKER_NAME if speaker_id == UNKNOWN_SPEAKER_ID else speaker_id
        text = " ".join(item.word.text for item in words_buffer).strip()
        segments.append(
            TranscriptSegment(
                start_seconds=words_buffer[0].word.start_seconds,
                end_seconds=words_buffer[-1].word.end_seconds,
                speaker_id=speaker_id,
                speaker_name=speaker_name,
                text=text,
                language=language,
                confidence=None,
                overlapping_speech=any(item.overlap_seconds == 0 for item in words_buffer),
                warnings=[],
            )
        )

    for previous, current in zip(aligned_words, aligned_words[1:], strict=False):
        silence_gap = current.word.start_seconds - previous.word.end_seconds
        current_duration = current.word.end_seconds - current_words[0].word.start_seconds
        speaker_changed = current.speaker_id != previous.speaker_id
        punctuation_break = previous.word.text.endswith((".", "?", "!")) and silence_gap > 0.2
        should_split = (
            speaker_changed
            or silence_gap > max_silence_seconds
            or current_duration > max_segment_duration
            or punctuation_break
        )

        if should_split:
            flush_segment(current_words)
            current_words = [current]
        else:
            current_words.append(current)

    flush_segment(current_words)
    return segments


def align_transcript(
    study_title: str,
    study_id: str | None,
    recording_filename: str,
    duration_seconds: float,
    asr_result: ASRResult,
    diarization_result: DiarizationResult,
) -> TranscriptDocument:
    """Create a transcript document from ASR and diarization results."""

    words = [
        word
        for segment in asr_result.segments
        for word in (
            segment.words
            or [
                ASRWord(
                    text=segment.text,
                    start_seconds=segment.start_seconds,
                    end_seconds=segment.end_seconds,
                    confidence=segment.confidence,
                )
            ]
        )
    ]
    aligned_words = assign_words_to_speakers(words, diarization_result.turns)
    segments = build_transcript_segments(aligned_words, asr_result.detected_language)
    languages = [asr_result.detected_language] if asr_result.detected_language else []
    return TranscriptDocument(
        study_title=study_title,
        study_id=study_id,
        recording_filename=recording_filename,
        duration_seconds=duration_seconds,
        languages=languages,
        provider_id=asr_result.provider_id,
        model_name=asr_result.model_name,
        segments=segments,
    )
