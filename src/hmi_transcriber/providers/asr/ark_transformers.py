"""Local Hugging Face Transformers provider for ARK-ASR style models."""

from __future__ import annotations

import importlib.util
import wave
from pathlib import Path
from typing import Any

from hmi_transcriber.domain.asr import ASRResult, ASRSegment, TranscriptionOptions


class ArkASRTransformersProvider:
    """ASR provider backed by a local Hugging Face Transformers model folder."""

    def __init__(
        self,
        model_name: str = "AutoArk-AI/ARK-ASR-3B",
        model_path: Path | None = None,
        device: str = "auto",
        compute_type: str = "auto",
        local_files_only: bool = False,
        chunk_length_seconds: int = 25,
        max_new_tokens: int = 512,
    ) -> None:
        self._model_name = model_name
        self._model_path = model_path
        self._device = device
        self._compute_type = compute_type
        self._local_files_only = local_files_only
        self._chunk_length_seconds = chunk_length_seconds
        self._max_new_tokens = max_new_tokens
        self._pipeline: Any | None = None

    @property
    def provider_id(self) -> str:
        return "ark-asr-transformers"

    def is_available(self) -> bool:
        return (
            importlib.util.find_spec("transformers") is not None
            and importlib.util.find_spec("torch") is not None
        )

    def load_model(self) -> None:
        import torch
        from transformers import pipeline

        model_reference = str(self._model_path) if self._model_path else self._model_name
        resolved_device = resolve_torch_device(torch, self._device)
        torch_dtype = resolve_torch_dtype(torch, self._compute_type, resolved_device)
        pipeline_device = -1 if resolved_device == "cpu" else 0

        model_kwargs: dict[str, Any] = {
            "trust_remote_code": True,
            "local_files_only": self._local_files_only,
            "torch_dtype": torch_dtype,
        }
        if resolved_device != "cpu":
            model_kwargs["attn_implementation"] = "sdpa"

        self._pipeline = pipeline(
            "automatic-speech-recognition",
            model=model_reference,
            trust_remote_code=True,
            device=pipeline_device,
            model_kwargs=model_kwargs,
        )

    def transcribe(self, audio_path: Path, options: TranscriptionOptions) -> ASRResult:
        if self._pipeline is None:
            raise RuntimeError("ArkASRTransformersProvider must be loaded before transcribe")

        warnings: list[str] = []
        generate_kwargs: dict[str, Any] = {
            "max_new_tokens": self._max_new_tokens,
            "do_sample": False,
        }
        if options.language_mode not in {"auto", "mixed"}:
            generate_kwargs["language"] = options.language_mode

        try:
            payload = self._pipeline(
                str(audio_path),
                chunk_length_s=self._chunk_length_seconds,
                batch_size=1,
                return_timestamps=True,
                generate_kwargs=generate_kwargs,
            )
        except Exception:
            warnings.append(
                "The selected model did not return timestamped chunks in this mode; "
                "using a single segment."
            )
            payload = self._pipeline(
                str(audio_path),
                generate_kwargs=generate_kwargs,
            )

        duration_seconds = wav_duration_seconds(audio_path)
        return normalize_transformers_payload(
            payload=payload,
            model_name=self._model_name,
            duration_seconds=duration_seconds,
            warnings=warnings,
        )

    def unload_model(self) -> None:
        self._pipeline = None


def resolve_torch_device(torch_module: Any, requested_device: str) -> str:
    if requested_device == "auto":
        return "cuda" if bool(torch_module.cuda.is_available()) else "cpu"
    return requested_device


def resolve_torch_dtype(torch_module: Any, compute_type: str, resolved_device: str) -> Any:
    if resolved_device == "cpu":
        return torch_module.float32
    if compute_type in {"float16", "fp16"}:
        return torch_module.float16
    if compute_type in {"bfloat16", "bf16"}:
        return torch_module.bfloat16
    if compute_type in {"float32", "fp32"}:
        return torch_module.float32
    return torch_module.bfloat16


def wav_duration_seconds(audio_path: Path) -> float:
    with wave.open(str(audio_path), "rb") as handle:
        frame_rate = handle.getframerate()
        frame_count = handle.getnframes()
    if frame_rate <= 0:
        return 0.0
    return float(frame_count) / float(frame_rate)


def normalize_transformers_payload(
    payload: object,
    model_name: str,
    duration_seconds: float,
    warnings: list[str] | None = None,
) -> ASRResult:
    warnings_list = list(warnings or [])
    if isinstance(payload, str):
        text = payload.strip()
        segments = build_single_segment(text, duration_seconds)
        return ASRResult(
            provider_id="ark-asr-transformers",
            model_name=model_name,
            detected_language=None,
            duration_seconds=duration_seconds,
            segments=segments,
            warnings=warnings_list,
        )

    payload_dict = payload if isinstance(payload, dict) else {}
    full_text = str(payload_dict.get("text", "")).strip()
    chunk_payloads = payload_dict.get("chunks", [])

    chunk_segments: list[ASRSegment] = []
    if isinstance(chunk_payloads, list):
        for index, chunk in enumerate(chunk_payloads):
            if not isinstance(chunk, dict):
                continue
            timestamp = chunk.get("timestamp") or chunk.get("timestamps")
            if (
                not isinstance(timestamp, list | tuple)
                or len(timestamp) != 2
                or timestamp[0] is None
                or timestamp[1] is None
            ):
                continue
            text = str(chunk.get("text", "")).strip() or f"Segment {index + 1}"
            chunk_segments.append(
                ASRSegment(
                    start_seconds=float(timestamp[0]),
                    end_seconds=float(timestamp[1]),
                    text=text,
                    language=None,
                    confidence=None,
                    words=[],
                )
            )

    segments = chunk_segments or build_single_segment(full_text, duration_seconds)

    if not segments or not segments[0].text:
        warnings_list.append("No transcript text was returned by the selected model.")

    return ASRResult(
        provider_id="ark-asr-transformers",
        model_name=model_name,
        detected_language=None,
        duration_seconds=duration_seconds,
        segments=segments,
        warnings=warnings_list,
    )


def build_single_segment(text: str, duration_seconds: float) -> list[ASRSegment]:
    cleaned_text = text.strip()
    if not cleaned_text:
        return []
    return [
        ASRSegment(
            start_seconds=0.0,
            end_seconds=duration_seconds,
            text=cleaned_text,
            language=None,
            confidence=None,
            words=[],
        )
    ]
