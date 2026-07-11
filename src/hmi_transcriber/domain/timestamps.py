"""Timestamp formatting helpers."""

from __future__ import annotations


def format_timestamp(total_seconds: float) -> str:
    """Format seconds into HH:MM:SS."""

    if total_seconds < 0:
        raise ValueError("total_seconds must be non-negative")

    rounded_seconds = int(total_seconds)
    hours, remainder = divmod(rounded_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
