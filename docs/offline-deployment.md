# Offline Deployment Guide

## Goal

Prepare everything on a connected staging machine, move it to a Windows machine with no internet access, and run the app fully offline.

## Assumptions

This guide assumes:

- Windows 10 or Windows 11 on both machines
- an `E:` drive is available on the target machine
- you will keep the same important paths on both machines
- you want the easiest first offline path, which is direct local `faster-whisper`
- you do not need a production installer yet

Recommended paths:

- app folder: `E:\apps\hmi-study-transcriber-<version>`
- Conda environment: `E:\conda-env\hmi-study-transcriber`
- model folder: `E:\Models\hmi-transcriber\SYSTRAN\faster-whisper-large-v3-turbo`
- workspace: `E:\speech-to-text-local\workspace`
- temp folder: `E:\Cache\speech-to-text-local`

## What to download on the connected machine

Minimum transfer set:

- the versioned app ZIP from GitHub Releases or the GitHub Actions artifact
- the fully created Conda environment at `E:\conda-env\hmi-study-transcriber`
- the faster-whisper model folder you want to use
- your MP4 test recordings if you want to validate immediately

Recommended optional items:

- `E:\miniconda3\` if you want Conda itself on the offline machine
- a copy of this repository source in addition to the versioned ZIP
- a copy of `E:\speech-to-text-local\workspace\app-config.json` after you have already tested settings once

## 1. Build and test on the connected staging machine

Create the environment:

```powershell
E:\miniconda3\Scripts\conda.exe env update -p E:\conda-env\hmi-study-transcriber -f environment.yml
```

Run the checks:

```powershell
conda run -p E:\conda-env\hmi-study-transcriber ruff check .
conda run -p E:\conda-env\hmi-study-transcriber pytest tests/unit -q
```

Build the versioned ZIP locally if you want your own bundle:

```powershell
conda run -p E:\conda-env\hmi-study-transcriber python scripts/build_release_artifact.py
```

That creates:

```text
dist\hmi-study-transcriber-<version>.zip
```

## 2. Download the faster-whisper model on the connected machine

Recommended command:

```powershell
conda run -p E:\conda-env\hmi-study-transcriber python -m huggingface_hub download SYSTRAN/faster-whisper-large-v3-turbo --local-dir E:\Models\hmi-transcriber\SYSTRAN\faster-whisper-large-v3-turbo
```

You can replace that repo with your own compatible Hugging Face fork if it is still in faster-whisper format.

Important note:

- direct local `faster-whisper` expects a faster-whisper or CTranslate2 model directory
- a raw GGUF file for `llama.cpp` is not the same thing
- if you want to use a runtime that exposes only its own server format, use the app's `openai-compatible-http` mode instead

## 3. Validate the configuration before transfer

Run the app once on the connected machine:

```powershell
start_hmi_transcriber.bat
```

In `Settings`:

- set `Workspace root` to `E:\speech-to-text-local\workspace`
- set `Temp root` to `E:\Cache\speech-to-text-local`
- set `Model storage path` to `E:\Models\hmi-transcriber`
- set `Active ASR model path` to `E:\Models\hmi-transcriber\SYSTRAN\faster-whisper-large-v3-turbo`
- click `Save settings`

This writes:

```text
E:\speech-to-text-local\workspace\app-config.json
```

You can copy that file to the offline machine so it does not need to be configured again.

A starting template is also included here:

- [config/app-config.offline.example.json](../config/app-config.offline.example.json)

## 4. Copy everything to the offline machine

Copy these items to external media and then onto the offline machine:

- `dist\hmi-study-transcriber-<version>.zip` or the downloaded GitHub release ZIP
- the entire `E:\conda-env\hmi-study-transcriber\` folder
- the entire `E:\Models\hmi-transcriber\SYSTRAN\faster-whisper-large-v3-turbo\` folder
- optionally `E:\speech-to-text-local\workspace\app-config.json`
- optionally `E:\miniconda3\` if you want Conda available there too

Unzip the app to:

```text
E:\apps\hmi-study-transcriber-<version>\
```

## 5. Start it on the offline machine

From the unzipped app folder, run:

```powershell
start_hmi_transcriber.bat
```

Launcher behavior:

- if `E:\miniconda3\Scripts\conda.exe` exists, it uses `conda run`
- otherwise it falls back to `E:\conda-env\hmi-study-transcriber\python.exe`

That means the copied environment folder is enough for the MVP path as long as it is placed at the expected `E:` location.

## 6. First offline verification

Before doing real work, test with one MP4 and confirm:

- the app opens
- `Settings` still points to the `E:` paths you expect
- the `New Job` page uses `faster-whisper`
- a transcript, Markdown file, PDF file, and manifest are generated

## If you want to use a local HTTP transcription server offline

This is optional. Only use it if you already have a local server on the offline machine that exposes an OpenAI-compatible transcription endpoint.

What changes:

- you still copy the app and Conda environment
- instead of setting `Active ASR model path`, set `Default HTTP base URL`
- on `New Job`, choose `openai-compatible-http`

For the first offline pilot, direct local `faster-whisper` is still the simpler and lower-risk recommendation.
