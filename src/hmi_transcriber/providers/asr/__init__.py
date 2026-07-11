"""ASR providers."""

from hmi_transcriber.providers.asr.base import ASRProvider
from hmi_transcriber.providers.asr.faster_whisper import FasterWhisperProvider
from hmi_transcriber.providers.asr.mock import MockASRProvider
from hmi_transcriber.providers.asr.openai_http import OpenAICompatibleHTTPASRProvider

__all__ = [
    "ASRProvider",
    "FasterWhisperProvider",
    "MockASRProvider",
    "OpenAICompatibleHTTPASRProvider",
]
