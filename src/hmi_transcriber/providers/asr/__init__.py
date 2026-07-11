"""ASR providers."""

from hmi_transcriber.providers.asr.base import ASRProvider
from hmi_transcriber.providers.asr.mock import MockASRProvider

__all__ = ["ASRProvider", "MockASRProvider"]
