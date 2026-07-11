"""OpenAI-compatible local HTTP ASR provider."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import httpx

from hmi_transcriber.domain.asr import ASRResult, ASRSegment, ASRWord, TranscriptionOptions


class OpenAICompatibleHTTPASRProvider:
    """ASR provider for local OpenAI-compatible transcription servers."""

    def __init__(
        self,
        model_name: str,
        base_url: str,
        transcription_path: str = "/v1/audio/transcriptions",
        timeout_seconds: int = 3600,
        api_key_env: str | None = None,
    ) -> None:
        self._model_name = model_name
        self._base_url = base_url.rstrip("/")
        self._transcription_path = transcription_path
        self._timeout_seconds = timeout_seconds
        self._api_key_env = api_key_env

    @property
    def provider_id(self) -> str:
        return "openai-compatible-http"

    def is_available(self) -> bool:
        return True

    def load_model(self) -> None:
        return None

    def transcribe(self, audio_path: Path, options: TranscriptionOptions) -> ASRResult:
        url = f"{self._base_url}{self._transcription_path}"
        headers: dict[str, str] = {}
        if self._api_key_env:
            api_key = os.getenv(self._api_key_env)
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"

        data: dict[str, str] = {
            "model": self._model_name,
            "response_format": "verbose_json",
        }
        if options.language_mode not in {"auto", "mixed"}:
            data["language"] = options.language_mode

        with audio_path.open("rb") as audio_handle:
            response = httpx.post(
                url,
                headers=headers,
                data=data,
                files={"file": (audio_path.name, audio_handle, "audio/wav")},
                timeout=self._timeout_seconds,
            )
        response.raise_for_status()
        payload = response.json()
        return normalize_openai_transcription_payload(payload, self._model_name)

    def unload_model(self) -> None:
        return None


def normalize_openai_transcription_payload(payload: dict[str, Any], model_name: str) -> ASRResult:
    """Convert a verbose JSON transcription payload into the internal schema."""

    segments: list[ASRSegment] = []
    for index, segment_payload in enumerate(payload.get("segments", [])):
        word_payloads = segment_payload.get("words", [])
        words = [
            ASRWord(
                text=str(item.get("word", "")).strip(),
                start_seconds=float(item.get("start", segment_payload.get("start", 0.0))),
                end_seconds=float(item.get("end", segment_payload.get("end", 0.0))),
                confidence=float(item["probability"]) if "probability" in item else None,
            )
            for item in word_payloads
        ]
        if not words:
            words = [
                ASRWord(
                    text=str(segment_payload.get("text", "")).strip(),
                    start_seconds=float(segment_payload.get("start", 0.0)),
                    end_seconds=float(segment_payload.get("end", 0.0)),
                    confidence=None,
                )
            ]
        segment_text = str(segment_payload.get("text", "")).strip()
        if not segment_text:
            segment_text = f"Segment {index + 1}"
        segments.append(
            ASRSegment(
                start_seconds=float(segment_payload.get("start", 0.0)),
                end_seconds=float(segment_payload.get("end", 0.0)),
                text=segment_text,
                language=payload.get("language"),
                confidence=None,
                words=words,
            )
        )

    if not segments and payload.get("text"):
        segments = [
            ASRSegment(
                start_seconds=0.0,
                end_seconds=float(payload.get("duration", 0.0)),
                text=str(payload["text"]).strip(),
                language=payload.get("language"),
                confidence=None,
                words=[],
            )
        ]

    return ASRResult(
        provider_id="openai-compatible-http",
        model_name=model_name,
        detected_language=payload.get("language"),
        duration_seconds=float(payload.get("duration", 0.0)),
        segments=segments,
        warnings=[],
    )
