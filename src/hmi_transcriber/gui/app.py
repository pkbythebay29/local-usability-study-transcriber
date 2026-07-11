"""Streamlit GUI for the local transcription workflow."""

from __future__ import annotations

from pathlib import Path
from typing import cast

import streamlit as st

from hmi_transcriber.config import AppConfig, ASRProfileConfig, AsrProviderLiteral
from hmi_transcriber.persistence import (
    load_config,
    load_manifest,
    load_transcript,
    save_config,
    save_manifest,
    save_transcript,
)
from hmi_transcriber.pipeline import ProcessingRequest, TranscriptionPipeline
from hmi_transcriber.services import detect_cpu_gpu_info, detect_ffmpeg_status
from hmi_transcriber.version import __version__

ASR_PROVIDER_OPTIONS = [
    "ark-asr-transformers",
    "faster-whisper",
    "openai-compatible-http",
    "mock",
]
DIARIZATION_PROVIDER_OPTIONS = ["simple", "mock", "pyannote"]


def config_path(config: AppConfig) -> Path:
    return config.workspace.workspace_root / "app-config.json"


def load_or_init_config() -> AppConfig:
    default_config = AppConfig()
    return load_config(config_path(default_config))


def list_job_manifest_paths(workspace_root: Path) -> list[Path]:
    return sorted(workspace_root.glob("*/outputs/manifest.json"), reverse=True)


def current_asr_profile(config: AppConfig) -> ASRProfileConfig:
    return config.asr.profiles[config.asr.active_profile]


def provider_index(provider_id: str) -> int:
    if provider_id in ASR_PROVIDER_OPTIONS:
        return ASR_PROVIDER_OPTIONS.index(provider_id)
    return 0


def render_asr_access_hint(
    config: AppConfig,
    asr_provider: str,
    asr_model_name: str,
    http_base_url: str,
) -> None:
    profile = current_asr_profile(config)
    configured_model_path = str(profile.model_path) if profile.model_path else "Not configured"

    if asr_provider == "ark-asr-transformers":
        st.info(
            "Direct local Hugging Face mode. This is the default path for ARK-ASR models such as "
            "AutoArk-AI/ARK-ASR-3B. Download the full model folder on a connected PC, copy it to "
            "the ASR machine, and point the active model path at that folder."
        )
        st.code(
            "\n".join(
                [
                    f"Active profile: {config.asr.active_profile}",
                    f"Configured model path: {configured_model_path}",
                    f"Model name for this job: {asr_model_name}",
                ]
            )
        )
        return

    if asr_provider == "faster-whisper":
        st.info(
            "Direct local faster-whisper mode. The app will use the active ASR profile "
            "model path if one is configured. If it is blank, faster-whisper will "
            "resolve the model by name instead."
        )
        st.code(
            "\n".join(
                [
                    f"Active profile: {config.asr.active_profile}",
                    f"Configured model path: {configured_model_path}",
                    f"Model name for this job: {asr_model_name}",
                ]
            )
        )
        return

    effective_url = http_base_url or profile.base_url or "Not configured"
    if asr_provider == "openai-compatible-http":
        st.info(
            "Local server mode. The app will send the cleaned WAV file to a local "
            "OpenAI-compatible transcription endpoint."
        )
        st.code(
            "\n".join(
                [
                    f"Active profile: {config.asr.active_profile}",
                    f"Effective base URL: {effective_url}",
                    f"Transcription path: {profile.transcription_path}",
                    f"Model name for this job: {asr_model_name}",
                ]
            )
        )
        return

    st.info("Mock mode. Useful for smoke tests when you want to verify the UI and export flow.")


def render_home(config: AppConfig) -> None:
    st.header("Home")
    ffmpeg_status = detect_ffmpeg_status()
    runtime_info = detect_cpu_gpu_info()
    profile = current_asr_profile(config)

    st.caption(f"Version {__version__}")

    status_columns = st.columns(2)
    status_columns[0].metric("FFmpeg", "Available" if ffmpeg_status["ffmpeg"] else "Missing")
    status_columns[1].metric("FFprobe", "Available" if ffmpeg_status["ffprobe"] else "Missing")

    st.write("Offline mode:", "Enabled" if config.workspace.offline_mode else "Disabled")
    st.write("Platform:", runtime_info["platform"])
    st.write("Processor:", runtime_info["processor"])
    st.write("CUDA:", runtime_info["cuda"])
    st.write("Active ASR profile:", config.asr.active_profile)
    st.write("Default ASR provider:", profile.provider)
    st.write("Default ASR model name:", profile.model_name)
    st.write(
        "Configured ASR model path:",
        str(profile.model_path) if profile.model_path else "Not configured",
    )

    st.subheader("Previous Jobs")
    manifest_paths = list_job_manifest_paths(config.workspace.workspace_root)
    if not manifest_paths:
        st.info("No jobs yet.")
        return

    for manifest_path in manifest_paths[:20]:
        manifest = load_manifest(manifest_path)
        if st.button(f"{manifest.study_title} ({manifest.job_id})", key=f"job-{manifest.job_id}"):
            st.session_state["selected_manifest_path"] = str(manifest_path)
            st.session_state["page"] = "Review"
            st.rerun()


def render_new_job(config: AppConfig) -> None:
    st.header("New Job")
    profile = current_asr_profile(config)
    upload = st.file_uploader("MP4 recording", type=["mp4", "m4v", "mov"])
    study_title = st.text_input("Study title", value="HMI Study")
    study_id = st.text_input("Study ID", value="")
    language_mode = st.selectbox("Language mode", ["auto", "de", "en", "mixed"], index=0)
    expected_speakers = st.selectbox("Expected speakers", [1, 2, 3, 4], index=1)
    asr_provider = st.selectbox(
        "ASR provider",
        ASR_PROVIDER_OPTIONS,
        index=provider_index(profile.provider),
    )
    asr_model_name = st.text_input("ASR model", value=profile.model_name)
    http_base_url = st.text_input("HTTP base URL", value=profile.base_url or "")
    diarization_provider = st.selectbox(
        "Diarization provider",
        DIARIZATION_PROVIDER_OPTIONS,
        index=DIARIZATION_PROVIDER_OPTIONS.index(
            config.diarization.profiles[config.diarization.active_profile].provider
        ),
    )
    denoise_mode = st.selectbox("Noise cleaning mode", ["off", "light", "industrial"], index=0)

    render_asr_access_hint(config, asr_provider, asr_model_name, http_base_url)

    if st.button("Start transcription", type="primary", disabled=upload is None):
        if upload is None:
            st.error("Please select an MP4 recording first.")
            return
        incoming_dir = config.workspace.temp_root / "incoming"
        incoming_dir.mkdir(parents=True, exist_ok=True)
        input_path = incoming_dir / upload.name
        input_path.write_bytes(upload.getbuffer())

        progress_messages: list[str] = []

        def on_stage(stage_name: str) -> None:
            progress_messages.append(stage_name)

        with st.status("Running local pipeline", expanded=True) as status:
            try:
                result = TranscriptionPipeline(config).run(
                    ProcessingRequest(
                        input_video_path=input_path,
                        study_title=study_title,
                        study_id=study_id or None,
                        language_mode=language_mode,
                        expected_speakers=expected_speakers,
                        asr_provider=asr_provider,
                        diarization_provider=diarization_provider,
                        asr_model_name=asr_model_name,
                        denoise_mode=denoise_mode,
                        http_base_url=http_base_url or None,
                    ),
                    stage_callback=on_stage,
                )
                for message in progress_messages:
                    st.write(message)
                status.update(label="Pipeline completed", state="complete")
                st.session_state["selected_manifest_path"] = result.manifest.artifacts.manifest_json
                st.session_state["page"] = "Review"
            except Exception as exc:
                for message in progress_messages:
                    st.write(message)
                status.update(label=f"Pipeline failed: {exc}", state="error")


def render_review(config: AppConfig) -> None:
    st.header("Review")
    manifest_path_raw = st.session_state.get("selected_manifest_path")
    if not manifest_path_raw:
        st.info("Choose a job from Home or create a new one.")
        return

    manifest_path = Path(manifest_path_raw)
    if not manifest_path.exists():
        st.error("Selected job manifest no longer exists.")
        return

    manifest = load_manifest(manifest_path)
    transcript_path = Path(manifest.artifacts.transcript_json)
    transcript = load_transcript(transcript_path)

    st.subheader(transcript.study_title)
    st.caption(f"Recording: {transcript.recording_filename}")

    cleaned_audio_path = Path(manifest.artifacts.cleaned_audio)
    if cleaned_audio_path.exists():
        st.audio(str(cleaned_audio_path))

    st.markdown("### Speaker Names")
    speaker_names = transcript.speaker_names()
    updated_names: dict[str, str] = {}
    for speaker_id, current_name in speaker_names.items():
        updated_names[speaker_id] = st.text_input(
            f"Rename {speaker_id}",
            value=current_name,
            key=f"rename-{speaker_id}",
        )

    st.markdown("### Segments")
    for index, segment in enumerate(transcript.segments):
        with st.expander(
            f"{segment.speaker_name} [{segment.start_seconds:.2f}-{segment.end_seconds:.2f}]",
            expanded=index < 5,
        ):
            available_speakers = list(updated_names.keys()) or [segment.speaker_id]
            segment.speaker_id = st.selectbox(
                "Speaker",
                available_speakers,
                index=available_speakers.index(segment.speaker_id)
                if segment.speaker_id in available_speakers
                else 0,
                key=f"speaker-{segment.segment_id}",
            )
            segment.speaker_name = updated_names.get(segment.speaker_id, segment.speaker_name)
            segment.start_seconds = st.number_input(
                "Start (seconds)",
                value=float(segment.start_seconds),
                step=0.1,
                key=f"start-{segment.segment_id}",
            )
            segment.end_seconds = st.number_input(
                "End (seconds)",
                value=float(segment.end_seconds),
                step=0.1,
                key=f"end-{segment.segment_id}",
            )
            new_text = st.text_area(
                "Transcript text",
                value=segment.text,
                key=f"text-{segment.segment_id}",
                height=100,
            )
            if new_text != segment.text:
                segment.apply_manual_edit(new_text)
            segment.excluded = st.checkbox(
                "Exclude from exports",
                value=segment.excluded,
                key=f"excluded-{segment.segment_id}",
            )
            if cleaned_audio_path.exists():
                st.audio(str(cleaned_audio_path), start_time=float(segment.start_seconds))

    if st.button("Save edits and regenerate exports", type="primary"):
        for speaker_id, speaker_name in updated_names.items():
            transcript.rename_speaker(speaker_id, speaker_name)
        save_transcript(transcript_path, transcript)
        TranscriptionPipeline(config).export_outputs(
            transcript,
            Path(manifest.artifacts.transcript_json),
            Path(manifest.artifacts.transcript_markdown),
            Path(manifest.artifacts.transcript_pdf),
        )
        save_manifest(manifest_path, manifest)
        st.success("Transcript and exports updated.")


def render_settings(config: AppConfig) -> AppConfig:
    st.header("Settings")
    st.caption(f"Configuration file: {config_path(config)}")

    workspace_root = st.text_input("Workspace root", value=str(config.workspace.workspace_root))
    temp_root = st.text_input("Temp root", value=str(config.workspace.temp_root))
    model_storage_path = st.text_input(
        "Model storage path", value=str(config.workspace.model_storage_path)
    )
    offline_mode = st.checkbox("Offline mode", value=config.workspace.offline_mode)
    active_asr = st.selectbox(
        "Default ASR profile",
        list(config.asr.profiles.keys()),
        index=list(config.asr.profiles.keys()).index(config.asr.active_profile),
    )
    active_diarization = st.selectbox(
        "Default diarization profile",
        list(config.diarization.profiles.keys()),
        index=list(config.diarization.profiles.keys()).index(config.diarization.active_profile),
    )

    profile = config.asr.profiles[active_asr]
    st.subheader("Active ASR profile settings")
    st.caption(
        "Use these fields to switch between the default ARK-ASR local model path, a faster-whisper "
        "folder, or a local HTTP transcription service."
    )
    profile_provider = st.selectbox(
        "Active ASR provider",
        ASR_PROVIDER_OPTIONS,
        index=provider_index(profile.provider),
    )
    profile_model_name = st.text_input("Active ASR model name", value=profile.model_name)
    profile_model_path = st.text_input(
        "Active ASR model path",
        value="" if profile.model_path is None else str(profile.model_path),
    )
    profile_device = st.text_input("Active ASR device", value=profile.device)
    profile_compute_type = st.text_input("Active ASR compute type", value=profile.compute_type)
    profile_base_url = st.text_input("Default HTTP base URL", value=profile.base_url or "")
    profile_transcription_path = st.text_input(
        "HTTP transcription path", value=profile.transcription_path
    )
    profile_timeout_seconds = st.number_input(
        "HTTP timeout seconds",
        min_value=1,
        step=1,
        value=profile.timeout_seconds,
    )
    profile_api_key_env = st.text_input(
        "HTTP API key environment variable",
        value=profile.api_key_env or "",
    )

    if st.button("Save settings"):
        config.workspace.workspace_root = Path(workspace_root)
        config.workspace.temp_root = Path(temp_root)
        config.workspace.model_storage_path = Path(model_storage_path)
        config.workspace.offline_mode = offline_mode
        config.asr.active_profile = active_asr
        config.diarization.active_profile = active_diarization

        selected_profile = config.asr.profiles[active_asr]
        selected_profile.provider = cast(AsrProviderLiteral, profile_provider)
        selected_profile.model_name = profile_model_name.strip() or selected_profile.model_name
        selected_profile.model_path = (
            Path(profile_model_path) if profile_model_path.strip() else None
        )
        selected_profile.device = profile_device.strip() or selected_profile.device
        selected_profile.compute_type = (
            profile_compute_type.strip() or selected_profile.compute_type
        )
        selected_profile.base_url = profile_base_url.strip() or None
        selected_profile.transcription_path = (
            profile_transcription_path.strip() or selected_profile.transcription_path
        )
        selected_profile.timeout_seconds = int(profile_timeout_seconds)
        selected_profile.api_key_env = profile_api_key_env.strip() or None

        save_config(config_path(config), config)
        st.success("Settings saved.")
    return config


def run() -> None:
    st.set_page_config(page_title="HMI Study Transcriber", layout="wide")
    config = load_or_init_config()
    config.workspace.workspace_root.mkdir(parents=True, exist_ok=True)
    config.workspace.temp_root.mkdir(parents=True, exist_ok=True)

    pages = ["Home", "New Job", "Review", "Settings"]
    default_page = st.session_state.get("page", "Home")
    current_page = st.sidebar.radio(
        "View",
        pages,
        index=pages.index(default_page) if default_page in pages else 0,
    )
    st.session_state["page"] = current_page

    if current_page == "Home":
        render_home(config)
    elif current_page == "New Job":
        render_new_job(config)
    elif current_page == "Review":
        render_review(config)
    else:
        render_settings(config)
