"""Markdown transcript export."""

from __future__ import annotations

from pathlib import Path

from jinja2 import Template

from hmi_transcriber.domain.timestamps import format_timestamp
from hmi_transcriber.domain.transcript import TranscriptDocument

MARKDOWN_TEMPLATE = Template(
    """# HMI Usability Study Transcript

Study: {{ document.study_title }}
{% if document.study_id %}Study ID: {{ document.study_id }}
{% endif %}Recording: {{ document.recording_filename }}
Duration: {{ format_timestamp(document.duration_seconds) }}
Languages: {{ languages }}

---

## Transcript

{% for segment in document.segments if not segment.excluded -%}
### [{{ format_timestamp(segment.start_seconds) }}
- {{ format_timestamp(segment.end_seconds) }}] {{ segment.speaker_name }}

{{ segment.text }}

{% endfor -%}
"""
)


def export_transcript_markdown(document: TranscriptDocument, output_path: Path) -> None:
    """Write a transcript document as Markdown."""

    languages = ", ".join(document.languages) if document.languages else "Unknown"
    output_path.write_text(
        MARKDOWN_TEMPLATE.render(
            document=document,
            format_timestamp=format_timestamp,
            languages=languages,
        ),
        encoding="utf-8",
    )
