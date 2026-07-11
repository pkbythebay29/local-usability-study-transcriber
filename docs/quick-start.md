# Quick Start

## 1. What this app needs

For the simplest local setup, keep these locations on `E:`:

- Conda environment: `E:\conda-env\hmi-study-transcriber`
- workspace: `E:\speech-to-text-local\workspace`
- temp files: `E:\Cache\speech-to-text-local`
- model files: `E:\Models\hmi-transcriber`

The app can reach a model in one of two ways:

- `faster-whisper`: the app loads the model itself from a local folder or from a cached model name
- `openai-compatible-http`: the app uploads the cleaned WAV file to a local transcription server URL

If you want the easiest first run, use `faster-whisper` with a local model folder.

## 2. Create the Conda environment

```powershell
E:\miniconda3\Scripts\conda.exe env update -p E:\conda-env\hmi-study-transcriber -f environment.yml
```

## 3. Confirm FFmpeg is available

The app expects `ffmpeg` and `ffprobe` from the Conda environment.

```powershell
conda run -p E:\conda-env\hmi-study-transcriber ffmpeg -version
conda run -p E:\conda-env\hmi-study-transcriber ffprobe -version
```

## 4. Download the local model if you are using faster-whisper

Recommended starter model:

- Hugging Face repo: `SYSTRAN/faster-whisper-large-v3-turbo`
- local folder: `E:\Models\hmi-transcriber\SYSTRAN\faster-whisper-large-v3-turbo`

On a machine with internet access:

```powershell
conda run -p E:\conda-env\hmi-study-transcriber python -m huggingface_hub download SYSTRAN/faster-whisper-large-v3-turbo --local-dir E:\Models\hmi-transcriber\SYSTRAN\faster-whisper-large-v3-turbo
```

What the app expects for direct local loading:

- the folder you point to must contain the faster-whisper model files
- for example `config.json`, tokenizer files, and the CTranslate2 model data
- if you leave the model path blank, the app will try to resolve the model by name instead

For an offline machine, do not leave the model path blank.

## 5. Start the app

```powershell
conda run -p E:\conda-env\hmi-study-transcriber streamlit run app.py
```

Or:

```powershell
start_hmi_transcriber.bat
```

## 6. Configure how the app accesses the model

In the app:

1. Open `Settings`
2. Confirm `Workspace root`, `Temp root`, and `Model storage path`
3. In `Active ASR profile settings`, set `Active ASR model path` to your local model folder if you are using `faster-whisper`
4. If you are using a local HTTP server instead, set `Default HTTP base URL`
5. Click `Save settings`

The saved configuration lives at:

```text
E:\speech-to-text-local\workspace\app-config.json
```

## 7. Process your first recording

Recommended first run inside the app:

1. Open `New Job`
2. Upload an `MP4`
3. Enter a study title
4. Set `ASR provider` to `faster-whisper`
5. Set `ASR model` to `large-v3-turbo`
6. Set `Diarization provider` to `simple`
7. Click `Start transcription`

Important behavior:

- with `faster-whisper`, the app uses the active ASR profile model path if you configured one
- with `openai-compatible-http`, the app posts the cleaned WAV file to the URL from `HTTP base URL` or the saved Settings default

## 8. Review and export

After processing finishes:

- open the `Review` page
- rename speakers
- edit transcript text
- exclude any segments you do not want exported
- click `Save edits and regenerate exports`

## 9. Find the outputs

Job outputs are written under:

```text
E:\speech-to-text-local\workspace\<job-id>\
```

Important files:

- `audio\original_extracted.wav`
- `audio\cleaned.wav`
- `outputs\transcript.json`
- `outputs\transcript.md`
- `outputs\transcript.pdf`
- `outputs\manifest.json`

## 10. If you want a local server instead of direct loading

Use this route only if you already have a local transcription server that exposes an OpenAI-compatible transcription endpoint.

Inside the app:

- switch `ASR provider` to `openai-compatible-http`
- set `HTTP base URL`, for example `http://127.0.0.1:8080`
- keep the `ASR model` field aligned with whatever model name your local server expects

For this MVP, direct local `faster-whisper` is the simpler recommendation than Ollama. If you use `llama.cpp` or another runtime, make sure it actually exposes a compatible `/v1/audio/transcriptions` endpoint before choosing the HTTP mode.

## Current limitations

- `simple` diarization is heuristic and meant as a usable fallback
- `pyannote` support is wired but optional
- audio cleaning is currently a passthrough copy in the MVP build
