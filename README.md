# HMI Study Transcriber

Windows-first, local-first transcription tooling for industrial HMI usability studies.

Free for research, education and other non-commercial purposes under the PolyForm Noncommercial License. Commercial use requires a separate paid licence.

This repository is currently at Milestone 0:

- repository skeleton;
- typed domain and configuration contracts;
- provider protocols;
- mock ASR and diarization providers;
- baseline tests and quality gates.

No media processing, real model inference, or GUI code is implemented yet.

## Licensing

- [LICENSE](LICENSE): PolyForm Noncommercial 1.0.0
- [COMMERCIAL-LICENSE.md](COMMERCIAL-LICENSE.md): commercial-use contact note

## Environment

The project uses Conda with Python 3.11. Create the environment on `E:`:

```powershell
E:\miniconda3\Scripts\conda.exe env create -p E:\conda-env\hmi-study-transcriber -f environment.yml
```

## Quality Gates

Run the Milestone 0 checks from the Conda environment:

```powershell
conda run -p E:\conda-env\hmi-study-transcriber ruff format --check .
conda run -p E:\conda-env\hmi-study-transcriber ruff check .
conda run -p E:\conda-env\hmi-study-transcriber mypy src
conda run -p E:\conda-env\hmi-study-transcriber bandit -r src -q
conda run -p E:\conda-env\hmi-study-transcriber pytest tests/unit -q
```