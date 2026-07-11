# HMI Study Transcriber

Windows-first, local-first transcription tooling for industrial HMI usability studies.

Free for research, education and other non-commercial purposes under the PolyForm Noncommercial License. Commercial use requires a separate paid licence.

This repository includes a runnable MVP with:

- MP4 validation and FFmpeg-based audio extraction
- swappable ASR providers for local Hugging Face models, `faster-whisper`, and local OpenAI-compatible HTTP servers
- lightweight local diarization providers for `mock`, `simple`, and optional `pyannote`
- timestamped transcript alignment, persistence, and export to JSON, Markdown, and PDF
- a Streamlit review app for local processing, speaker renaming, transcript edits, and export refresh

## Default Runtime and Model

The default runtime path for normal users is Docker.

The default ASR configuration is:

- provider: `ark-asr-transformers`
- model repo: `AutoArk-AI/ARK-ASR-3B`
- local model folder: `<data-root>\models\ARK-ASR-3B`

The default model page is:

- [AutoArk-AI/ARK-ASR-3B](https://huggingface.co/AutoArk-AI/ARK-ASR-3B)
- [Files tab](https://huggingface.co/AutoArk-AI/ARK-ASR-3B/tree/main)

That model is a Hugging Face Transformers checkpoint with custom `arkasr` code. It is not a GGUF file and it is not a faster-whisper folder.

## Included Windows Helpers

Docker helpers:

- `docker_download_model.bat`
- `docker_run_hmi_transcriber.bat`
- `docker_save_image_for_offline.bat`

Conda helpers:

- `download_model_conda.bat`
- `start_hmi_transcriber.bat`

All four launcher and downloader scripts accept the same optional arguments:

```powershell
download_model_conda.bat <provider> <model-name> <model-folder>
start_hmi_transcriber.bat <provider> <model-name> <model-folder>
docker_download_model.bat <provider> <model-name> <model-folder>
docker_run_hmi_transcriber.bat <provider> <model-name> <model-folder>
```

If you omit the arguments, they use the default ARK model.

## Model Files

For `AutoArk-AI/ARK-ASR-3B`, the helper downloads the files the app expects for local inference, including:

- `model-00001-of-00002.safetensors`
- `model-00002-of-00002.safetensors`
- `model.safetensors.index.json`
- `config.json`
- `configuration_arkasr.py`
- `modeling_arkasr.py`
- `modeling_audio.py`
- `processing_arkasr.py`
- `processor_config.json`
- `preprocessor_config.json`
- `tokenizer.json`
- `tokenizer_config.json`
- `vocab.json`
- `merges.txt`
- `added_tokens.json`
- `chat_template.jinja`
- `generation_config.json`
- `special_tokens_map.json`

## Quick Start

Start with [docs/quick-start.md](docs/quick-start.md).

That guide covers:

- Docker quick start for normal users
- Conda quick start for local non-Docker runs
- exact steps for downloading the default model on a connected PC
- exact steps for moving the model to an air-gapped PC
- exact steps for switching to a different model later

For the fuller transfer checklist, see [docs/offline-deployment.md](docs/offline-deployment.md).

## Default Commands

Docker runtime with the default model:

```powershell
set HMI_TRANSCRIBER_DATA_ROOT=D:\hmi-transcriber-data
docker pull ghcr.io/pkbythebay29/local-usability-study-transcriber:latest
docker_download_model.bat
docker_run_hmi_transcriber.bat
```

Conda runtime with the default model:

```powershell
conda env update -p D:\conda-env\hmi-study-transcriber -f environment.yml
set HMI_TRANSCRIBER_CONDA_EXE=D:\miniconda3\Scripts\conda.exe
set HMI_TRANSCRIBER_ENV_PATH=D:\conda-env\hmi-study-transcriber
set HMI_TRANSCRIBER_DATA_ROOT=D:\hmi-transcriber-data
download_model_conda.bat
start_hmi_transcriber.bat
```

## Example Model Swap

Switch to faster-whisper `large-v3-turbo`:

```powershell
docker_download_model.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
docker_run_hmi_transcriber.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
```

Or with Conda:

```powershell
download_model_conda.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
start_hmi_transcriber.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
```

## Development Environment

The repository uses Conda with Python 3.11 for development and validation.

## Quality Gates

Run the checks from the Conda environment:

```powershell
conda run -p <your-conda-env-path> ruff format --check .
conda run -p <your-conda-env-path> ruff check .
conda run -p <your-conda-env-path> mypy src
conda run -p <your-conda-env-path> bandit -r src -q
conda run -p <your-conda-env-path> pytest -q
```

## Licensing

- [LICENSE](LICENSE): PolyForm Noncommercial 1.0.0
- [COMMERCIAL-LICENSE.md](COMMERCIAL-LICENSE.md): commercial-use contact note
