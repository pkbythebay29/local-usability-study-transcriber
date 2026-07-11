# HMI Study Transcriber

Windows-first, local-first transcription tooling for industrial HMI usability studies.

Free for research, education and other non-commercial purposes under the PolyForm Noncommercial License. Commercial use requires a separate paid licence.

This repository now includes a runnable MVP:

- MP4 validation and FFmpeg-based audio extraction;
- swappable ASR providers for `mock`, `faster-whisper`, and local OpenAI-compatible HTTP servers;
- lightweight local diarization providers for `mock`, `simple`, and optional `pyannote`;
- timestamped transcript alignment, persistence, and export to JSON, Markdown, and PDF;
- a Streamlit review app for local processing, speaker renaming, transcript edits, and export refresh.

The first recommended local path is:

- `faster-whisper` directly inside the app for the easiest setup;
- `openai-compatible-http` if you prefer to point the app at a separate local inference server.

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

## Quick Start

See [docs/quick-start.md](docs/quick-start.md) for a short first-run guide covering:

- Conda environment setup;
- first app launch;
- recommended local ASR choice;
- how to process your first MP4;
- where outputs are written.

## Quality Gates

Run the current checks from the Conda environment:

```powershell
conda run -p E:\conda-env\hmi-study-transcriber ruff format --check .
conda run -p E:\conda-env\hmi-study-transcriber ruff check .
conda run -p E:\conda-env\hmi-study-transcriber mypy src
conda run -p E:\conda-env\hmi-study-transcriber bandit -r src -q
conda run -p E:\conda-env\hmi-study-transcriber pytest tests/unit -q
```