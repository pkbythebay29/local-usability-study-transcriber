# Quick Start

## 1. Create the Conda environment

```powershell
E:\miniconda3\Scripts\conda.exe env update -p E:\conda-env\hmi-study-transcriber -f environment.yml
```

## 2. Confirm FFmpeg is available

The app expects `ffmpeg` and `ffprobe` from the Conda environment.

Quick check:

```powershell
conda run -p E:\conda-env\hmi-study-transcriber ffmpeg -version
conda run -p E:\conda-env\hmi-study-transcriber ffprobe -version
```

## 3. Pick the easiest ASR path

Recommended first run:

- use `faster-whisper`
- model: `large-v3-turbo`
- diarization: `simple`

This is the simplest local setup for trying the app end to end.

## 4. Start the app

```powershell
conda run -p E:\conda-env\hmi-study-transcriber streamlit run app.py
```

Or:

```powershell
start_hmi_transcriber.bat
```

## 5. Process your first recording

In the app:

1. Open `New Job`
2. Upload an `MP4`
3. Enter a study title
4. Leave `ASR provider` as `faster-whisper`
5. Leave `Diarization provider` as `simple`
6. Click `Start transcription`

## 6. Review and export

After processing finishes:

- open the `Review` page
- rename speakers
- edit transcript text
- exclude any segments you do not want exported
- click `Save edits and regenerate exports`

## 7. Find the outputs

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

## 8. Optional next step: local server ASR

If you later want to use a separate local inference server:

- switch `ASR provider` to `openai-compatible-http`
- enter the server URL, for example `http://127.0.0.1:8080`

That path is useful if you later stand up a Whisper-compatible local service based on your preferred runtime.

## Current limitations

- `simple` diarization is heuristic and meant as a usable fallback
- `pyannote` support is wired but optional
- audio cleaning is currently a passthrough copy in the MVP build