"""Pipeline orchestration."""

from __future__ import annotations

import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Protocol

from pydantic import BaseModel, ConfigDict, Field

from hmi_transcriber.config import AppConfig
from hmi_transcriber.domain.asr import ASRResult, TranscriptionOptions
from hmi_transcriber.domain.diarization import DiarizationOptions, DiarizationResult
from hmi_transcriber.domain.job import JobArtifactPaths, JobManifest, JobStageStatus, utc_now_iso
from hmi_transcriber.domain.transcript import TranscriptDocument
from hmi_transcriber.exporters import (
    export_transcript_json,
    export_transcript_markdown,
    export_transcript_pdf,
)
from hmi_transcriber.persistence import save_json_dict, save_manifest, save_transcript
from hmi_transcriber.providers.asr import (
    ArkASRTransformersProvider,
    FasterWhisperProvider,
    MockASRProvider,
    OpenAICompatibleHTTPASRProvider,
)
from hmi_transcriber.providers.diarization import (
    MockDiarizationProvider,
    PyannoteDiarizationProvider,
    SimpleDiarizationProvider,
)
from hmi_transcriber.services import (
    align_transcript,
    analyze_wav,
    build_job_paths,
    extract_audio,
    prepare_clean_audio,
    validate_media,
)

StageCallback = Callable[[str], None]


class SupportsASR(Protocol):
    @property
    def provider_id(self) -> str: ...

    def load_model(self) -> None: ...

    def transcribe(self, audio_path: Path, options: TranscriptionOptions) -> ASRResult: ...

    def unload_model(self) -> None: ...


class SupportsDiarize(Protocol):
    @property
    def provider_id(self) -> str: ...

    def diarize(self, audio_path: Path, options: DiarizationOptions) -> DiarizationResult: ...


class ProcessingRequest(BaseModel):
    """User-selected processing settings."""

    model_config = ConfigDict(extra="forbid")

    input_video_path: Path
    study_title: str
    study_id: str | None = None
    language_mode: str = "auto"
    expected_speakers: int | None = Field(default=1, ge=1)
    asr_provider: str = "ark-asr-transformers"
    diarization_provider: str = "simple"
    asr_model_name: str = "AutoArk-AI/ARK-ASR-3B"
    denoise_mode: str = "off"
    http_base_url: str | None = None


class ProcessingResult(BaseModel):
    """Outputs from a pipeline run."""

    model_config = ConfigDict(extra="forbid")

    manifest: JobManifest
    transcript: TranscriptDocument


class TranscriptionPipeline:
    """Runs the local transcription workflow."""

    def __init__(self, config: AppConfig) -> None:
        self._config = config

    def run(
        self,
        request: ProcessingRequest,
        stage_callback: StageCallback | None = None,
    ) -> ProcessingResult:
        job_paths = build_job_paths(self._config.workspace.workspace_root, request.study_title)
        copied_input = job_paths.input_dir / request.input_video_path.name
        shutil.copyfile(request.input_video_path, copied_input)

        extracted_audio = job_paths.audio_dir / "original_extracted.wav"
        cleaned_audio = job_paths.audio_dir / "cleaned.wav"
        transcript_json = job_paths.outputs_dir / "transcript.json"
        transcript_markdown = job_paths.outputs_dir / "transcript.md"
        transcript_pdf = job_paths.outputs_dir / "transcript.pdf"
        manifest_json = job_paths.outputs_dir / "manifest.json"
        raw_asr_json = job_paths.raw_dir / "asr_result.json"
        raw_diarization_json = job_paths.raw_dir / "diarization_result.json"

        manifest = JobManifest(
            job_id=job_paths.job_id,
            study_title=request.study_title,
            study_id=request.study_id,
            recording_filename=request.input_video_path.name,
            asr_provider_id=request.asr_provider,
            diarization_provider_id=request.diarization_provider,
            artifacts=JobArtifactPaths(
                input_video=str(copied_input),
                extracted_audio=str(extracted_audio),
                cleaned_audio=str(cleaned_audio),
                transcript_json=str(transcript_json),
                transcript_markdown=str(transcript_markdown),
                transcript_pdf=str(transcript_pdf),
                manifest_json=str(manifest_json),
                raw_asr_json=str(raw_asr_json),
                raw_diarization_json=str(raw_diarization_json),
            ),
        )
        save_manifest(manifest_json, manifest)

        def mark_stage(stage_name: str) -> None:
            if stage_callback is not None:
                stage_callback(stage_name)
            manifest.stages.append(JobStageStatus(name=stage_name, started_at=utc_now_iso()))
            manifest.status = stage_name
            save_manifest(manifest_json, manifest)

        def complete_stage(warnings: list[str] | None = None) -> None:
            current_stage = manifest.stages[-1]
            current_stage.completed_at = utc_now_iso()
            if warnings:
                current_stage.warnings.extend(warnings)
                manifest.warnings.extend(warnings)
            save_manifest(manifest_json, manifest)

        mark_stage("Validating video")
        validate_media(copied_input)
        complete_stage()

        mark_stage("Extracting audio")
        extract_audio(copied_input, extracted_audio)
        audio_analysis = analyze_wav(extracted_audio)
        complete_stage()

        mark_stage("Cleaning audio")
        clean_audio_path, clean_warnings = prepare_clean_audio(
            extracted_audio, cleaned_audio, request.denoise_mode
        )
        complete_stage(clean_warnings)

        mark_stage("Transcribing")
        asr_provider = self._build_asr_provider(request)
        asr_provider.load_model()
        asr_result = asr_provider.transcribe(
            clean_audio_path,
            TranscriptionOptions(
                language_mode=request.language_mode,
                expected_speakers=request.expected_speakers,
            ),
        )
        asr_provider.unload_model()
        save_json_dict(raw_asr_json, asr_result.model_dump(mode="json"))
        complete_stage(asr_result.warnings)

        mark_stage("Detecting speakers")
        diarization_provider = self._build_diarization_provider(request)
        if hasattr(diarization_provider, "load_model"):
            diarization_provider.load_model()
        diarization_result = diarization_provider.diarize(
            clean_audio_path,
            DiarizationOptions(expected_speakers=request.expected_speakers),
        )
        save_json_dict(raw_diarization_json, diarization_result.model_dump(mode="json"))
        complete_stage(diarization_result.warnings)

        mark_stage("Aligning transcript")
        transcript = align_transcript(
            study_title=request.study_title,
            study_id=request.study_id,
            recording_filename=request.input_video_path.name,
            duration_seconds=audio_analysis.duration_seconds,
            asr_result=asr_result,
            diarization_result=diarization_result,
        )
        complete_stage()

        mark_stage("Exporting")
        self.export_outputs(transcript, transcript_json, transcript_markdown, transcript_pdf)
        complete_stage()

        manifest.status = "completed"
        save_transcript(transcript_json, transcript)
        save_manifest(manifest_json, manifest)
        return ProcessingResult(manifest=manifest, transcript=transcript)

    def export_outputs(
        self,
        transcript: TranscriptDocument,
        json_path: Path,
        markdown_path: Path,
        pdf_path: Path,
    ) -> None:
        export_transcript_json(transcript, json_path)
        export_transcript_markdown(transcript, markdown_path)
        export_transcript_pdf(transcript, pdf_path)

    def _build_asr_provider(self, request: ProcessingRequest) -> SupportsASR:
        if request.asr_provider == "mock":
            return MockASRProvider(model_name=request.asr_model_name)
        if request.asr_provider == "ark-asr-transformers":
            profile = self._config.asr.profiles[self._config.asr.active_profile]
            return ArkASRTransformersProvider(
                model_name=request.asr_model_name,
                model_path=profile.model_path,
                device=profile.device,
                compute_type=profile.compute_type,
                local_files_only=self._config.workspace.offline_mode,
            )
        if request.asr_provider == "faster-whisper":
            profile = self._config.asr.profiles[self._config.asr.active_profile]
            return FasterWhisperProvider(
                model_name=request.asr_model_name,
                model_path=profile.model_path,
                device=profile.device,
                compute_type=profile.compute_type,
                download_root=self._config.workspace.model_storage_path / "hf-cache",
                local_files_only=self._config.workspace.offline_mode,
            )
        if request.asr_provider == "openai-compatible-http":
            profile = self._config.asr.profiles[self._config.asr.active_profile]
            base_url = request.http_base_url or profile.base_url
            if not base_url:
                raise ValueError("A base URL is required for the HTTP ASR provider.")
            return OpenAICompatibleHTTPASRProvider(
                model_name=request.asr_model_name,
                base_url=base_url,
                transcription_path=profile.transcription_path,
                timeout_seconds=profile.timeout_seconds,
                api_key_env=profile.api_key_env,
            )
        raise ValueError(f"Unsupported ASR provider: {request.asr_provider}")

    def _build_diarization_provider(self, request: ProcessingRequest) -> SupportsDiarize:
        if request.diarization_provider == "mock":
            return MockDiarizationProvider()
        if request.diarization_provider == "simple":
            return SimpleDiarizationProvider()
        if request.diarization_provider == "pyannote":
            return PyannoteDiarizationProvider()
        raise ValueError(f"Unsupported diarization provider: {request.diarization_provider}")
