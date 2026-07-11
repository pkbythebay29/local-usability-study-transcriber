# HMI Study Transcriber

Windows-first, local-first transcription tooling for industrial HMI usability studies.

Free for research, education and other non-commercial purposes under the PolyForm Noncommercial License. Commercial use requires a separate paid licence.

This repository includes a runnable MVP with:

- MP4 validation and FFmpeg-based audio extraction
- swappable ASR providers for `mock`, `faster-whisper`, and local OpenAI-compatible HTTP servers
- lightweight local diarization providers for `mock`, `simple`, and optional `pyannote`
- timestamped transcript alignment, persistence, and export to JSON, Markdown, and PDF
- a Streamlit review app for local processing, speaker renaming, transcript edits, and export refresh

## Recommended User Path

For normal day-to-day users, the recommended path is now:

- use the published Docker image
- download the inference model from Hugging Face with the included helper
- run the app with the included Windows Docker launcher
- choose any data root you want instead of being tied to `E:`

Conda remains the supported development and validation path for this repository.

## Folder Flexibility

The app and helper scripts no longer require `E:`.

Default locations:

- data root: `%USERPROFILE%\hmi-transcriber-data`
- transfer root: `%USERPROFILE%\Downloads\hmi-transcriber-transfer`
- Conda env path for the Windows launcher: `%USERPROFILE%\hmi-transcriber-conda\hmi-study-transcriber`

Optional overrides:

- `HMI_TRANSCRIBER_DATA_ROOT`
- `HMI_TRANSCRIBER_TRANSFER_ROOT`
- `HMI_TRANSCRIBER_MODEL_SUBDIR`
- `HMI_TRANSCRIBER_CONDA_EXE`
- `HMI_TRANSCRIBER_ENV_PATH`

## Hugging Face Model Source

The default inference model is `large-v3-turbo` through `faster-whisper`.
In the `faster-whisper` build used by this project, that alias resolves to the public Hugging Face repo:

- `mobiuslabsgmbh/faster-whisper-large-v3-turbo`

The included downloader only pulls the app-ready inference files used by `faster-whisper`:

- `model.bin`
- `config.json`
- `tokenizer.json`
- `preprocessor_config.json`
- `vocabulary.*`

## Quick Start

Start with [docs/quick-start.md](docs/quick-start.md).
That guide is now Docker-first and explains:

- how to pull the image
- how to choose your own folders
- how to download the Hugging Face model
- how to run the app with one Windows batch file
- how to prepare an offline machine

For the fuller transfer checklist, see [docs/offline-deployment.md](docs/offline-deployment.md).

## Docker Runtime

Included Windows helpers:

- `docker_download_model.bat`
- `docker_run_hmi_transcriber.bat`
- `docker_save_image_for_offline.bat`

The release workflow also publishes:

- a versioned ZIP artifact
- a Docker image to GHCR
- a downloadable Docker image tarball artifact for releases

## Development Environment

The project still uses Conda with Python 3.11 for development and tests. The launcher can point to any Conda installation and env path through environment variables.

Example:

```powershell
set HMI_TRANSCRIBER_CONDA_EXE=D:\miniconda3\Scripts\conda.exe
set HMI_TRANSCRIBER_ENV_PATH=D:\conda-env\hmi-study-transcriber
```

## Licensing

- [LICENSE](LICENSE): PolyForm Noncommercial 1.0.0
- [COMMERCIAL-LICENSE.md](COMMERCIAL-LICENSE.md): commercial-use contact note

## Quality Gates

Run the current checks from the Conda environment:

```powershell
conda run -p <your-conda-env-path> ruff format --check .
conda run -p <your-conda-env-path> ruff check .
conda run -p <your-conda-env-path> mypy src
conda run -p <your-conda-env-path> bandit -r src -q
conda run -p <your-conda-env-path> pytest tests/unit -q
```
