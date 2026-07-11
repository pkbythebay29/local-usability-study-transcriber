import pytest
from pydantic import ValidationError

from hmi_transcriber.domain.asr import ASRWord
from hmi_transcriber.domain.timestamps import format_timestamp


def test_format_timestamp_rounds_down_to_seconds() -> None:
    assert format_timestamp(3723.91) == "01:02:03"


def test_format_timestamp_rejects_negative_values() -> None:
    with pytest.raises(ValueError):
        format_timestamp(-0.1)


def test_timestamped_models_reject_invalid_ranges() -> None:
    with pytest.raises(ValidationError):
        ASRWord(text="oops", start_seconds=2.0, end_seconds=1.0)
