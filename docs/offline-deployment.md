# Offline Deployment Guide

## Goal

Prepare an inference-only Docker setup on a connected machine, move it to a Windows machine with no internet access, and run the app fully offline.

## Recommended end-user path

Use:

- the public Docker image for the app runtime
- the public Hugging Face model snapshot for inference
- the included Windows launch scripts

Do not add any training or model conversion steps for the normal user path.

## Assumptions

This guide assumes:

- Windows 10 or Windows 11 on both machines
- Docker Desktop is available on both machines
- an `E:` drive is available on the target machine
- you want the easiest first offline path, which is `faster-whisper` with `large-v3-turbo`
- the model should come from Hugging Face only

Recommended host paths:

- workspace: `E:\speech-to-text-local\workspace`
- temp folder: `E:\Cache\speech-to-text-local`
- model folder: `E:\Models\hmi-transcriber\faster-whisper-large-v3-turbo`
- exported Docker image tar: `E:\transfer\local-usability-study-transcriber-docker-latest.tar`

## What to download on the connected machine

Application runtime:

- Docker image: `ghcr.io/pkbythebay29/local-usability-study-transcriber:latest`

Inference model:

- Hugging Face repo used by `large-v3-turbo` in this project: `mobiuslabsgmbh/faster-whisper-large-v3-turbo`

Expected app-ready files in the model folder:

- `model.bin`
- `config.json`
- `tokenizer.json`
- `preprocessor_config.json`
- `vocabulary.*`

## 1. Pull the Docker image

```powershell
docker pull ghcr.io/pkbythebay29/local-usability-study-transcriber:latest
```

## 2. Download the Hugging Face model snapshot

Recommended one-liner:

```powershell
docker run --rm -v E:\Models\hmi-transcriber:/data/models ghcr.io/pkbythebay29/local-usability-study-transcriber:latest python scripts/download_hf_model.py --model-name large-v3-turbo --output-dir /data/models/faster-whisper-large-v3-turbo
```

Or use:

```powershell
docker_download_model.bat
```

Important note:

- keep the whole directory
- do not replace it with a single `.gguf` file
- this path is specifically for `faster-whisper` inference

## 3. Export the Docker image for transfer

Use:

```powershell
docker_save_image_for_offline.bat
```

That writes:

```text
E:\transfer\local-usability-study-transcriber-docker-latest.tar
```

## 4. Copy everything to the offline machine

Copy these items to removable storage and then to the offline machine:

- `E:\transfer\local-usability-study-transcriber-docker-latest.tar`
- `E:\Models\hmi-transcriber\faster-whisper-large-v3-turbo\`

Optional but useful:

- one or two MP4 test recordings
- a copy of this repository ZIP release for documentation and scripts

## 5. Load the image on the offline machine

```powershell
docker load -i E:\transfer\local-usability-study-transcriber-docker-latest.tar
```

## 6. Place the model folder on the offline machine

Copy the downloaded Hugging Face model folder to:

```text
E:\Models\hmi-transcriber\faster-whisper-large-v3-turbo\
```

## 7. Run the app offline

Use:

```powershell
docker_run_hmi_transcriber.bat
```

That launcher mounts:

- `E:\speech-to-text-local\workspace` to `/data/workspace`
- `E:\Models\hmi-transcriber` to `/data/models`
- `E:\Cache\speech-to-text-local` to `/data/temp`

It also sets the default inference model path to:

- `/data/models/faster-whisper-large-v3-turbo`

## 8. First offline verification

Before doing real work, test with one MP4 and confirm:

- the app opens at `http://localhost:8501`
- the `Home` page shows the expected model path
- the `New Job` page uses `faster-whisper`
- a transcript, Markdown file, PDF file, and manifest are generated

## Conda note

Conda is still the required path for development and test work in this repository, but it is no longer the recommended day-to-day runtime path for non-developer users.
