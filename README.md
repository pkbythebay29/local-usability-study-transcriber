# HMI Study Transcriber

Windows-first, local-first transcription tooling for industrial HMI usability studies.

Free for research, education and other non-commercial purposes under the PolyForm Noncommercial License. Commercial use requires a separate paid licence.

This repository includes a runnable MVP with:

- MP4 validation and FFmpeg-based audio extraction
- swappable ASR providers for `mock`, `faster-whisper`, and local OpenAI-compatible HTTP servers
- lightweight local diarization providers for `mock`, `simple`, and optional `pyannote`
- timestamped transcript alignment, persistence, and export to JSON, Markdown, and PDF
- a Streamlit review app for local processing, speaker renaming, transcript edits, and export refresh

## Recommended First Run

The easiest offline-capable path is:

- `faster-whisper` as the ASR provider
- a predownloaded local faster-whisper model directory on `E:`
- `simple` diarization

If you prefer a separate inference service, the app can also send audio to a local OpenAI-compatible transcription endpoint.

## Licensing

- [LICENSE](LICENSE): PolyForm Noncommercial 1.0.0
- [COMMERCIAL-LICENSE.md](COMMERCIAL-LICENSE.md): commercial-use contact note

## Environment

The project uses Conda with Python 3.11. Create the environment on `E:`:

```powershell
E:\miniconda3\Scripts\conda.exe env create -p E:\conda-env\hmi-study-transcriber -f environment.yml
```

## Run The App

Start the local GUI with:

```powershell
conda run -p E:\conda-env\hmi-study-transcriber streamlit run app.py
```

Or use:

```powershell
start_hmi_transcriber.bat
```

The launcher first tries `E:\miniconda3\Scripts\conda.exe`. If that is not present, it falls back to `E:\conda-env\hmi-study-transcriber\python.exe` so a copied environment can still run on an offline machine.

## Model Access

The app supports two model access patterns:

- `faster-whisper`: the app loads a model directly from a local model folder or, if no folder is configured, by model name through the faster-whisper cache.
- `openai-compatible-http`: the app sends the cleaned WAV file to a local transcription server URL such as `http://127.0.0.1:8080/v1/audio/transcriptions`.

For an offline deployment, set the active ASR profile model path in the app Settings page or edit `E:\speech-to-text-local\workspace\app-config.json`.

## Quick Start And Offline Setup

- [docs/quick-start.md](docs/quick-start.md): first-run steps, model configuration, and first transcription
- [docs/offline-deployment.md](docs/offline-deployment.md): what to download, what to copy to the offline machine, and the assumptions behind that workflow

## Release Artifact

The repository now includes a versioned artifact pipeline:

- `scripts/build_release_artifact.py` creates `dist/hmi-study-transcriber-<version>.zip`
- `.github/workflows/build-artifact.yml` uploads that ZIP as a workflow artifact
- pushing a `v*` tag also attaches the ZIP and SHA256 file to a GitHub Release

That artifact is the recommended starting point for a local install or an offline transfer kit.

## Quality Gates

Run the current checks from the Conda environment:

```powershell
conda run -p E:\conda-env\hmi-study-transcriber ruff format --check .
conda run -p E:\conda-env\hmi-study-transcriber ruff check .
conda run -p E:\conda-env\hmi-study-transcriber mypy src
conda run -p E:\conda-env\hmi-study-transcriber bandit -r src -q
conda run -p E:\conda-env\hmi-study-transcriber pytest tests/unit -q
```
