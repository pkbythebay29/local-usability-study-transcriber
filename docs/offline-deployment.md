# Offline Deployment Guide

## Goal

Prepare an inference-only Docker setup on a connected machine, move it to a Windows machine with no internet access, and run the app fully offline.

## Recommended end-user path

Use:

- the public Docker image for the app runtime
- the public Hugging Face model snapshot for inference
- the included Windows launch scripts

Do not add any training or model conversion steps for the normal user path.

## Folder flexibility

The app no longer requires `E:`.

Defaults:

- data root: `%USERPROFILE%\hmi-transcriber-data`
- transfer root: `%USERPROFILE%\Downloads\hmi-transcriber-transfer`

Optional overrides:

- `HMI_TRANSCRIBER_DATA_ROOT`
- `HMI_TRANSCRIBER_TRANSFER_ROOT`
- `HMI_TRANSCRIBER_MODEL_SUBDIR`

Examples of valid locations:

- `C:\Users\<you>\hmi-transcriber-data`
- `D:\apps\hmi-transcriber-data`
- `E:\speech\hmi-transcriber-data`

## Assumptions

This guide assumes:

- Windows 10 or Windows 11 on both machines
- Docker Desktop is available on both machines
- you want the easiest first offline path, which is `faster-whisper` with `large-v3-turbo`
- the model should come from Hugging Face only

Recommended host structure under your chosen data root:

- `<data-root>\workspace`
- `<data-root>\temp`
- `<data-root>\models\faster-whisper-large-v3-turbo`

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

## 1. Choose your folders

Example:

```powershell
set HMI_TRANSCRIBER_DATA_ROOT=D:\hmi-transcriber-data
set HMI_TRANSCRIBER_TRANSFER_ROOT=D:\hmi-transcriber-transfer
```

If you skip this, the scripts use the defaults under `%USERPROFILE%`.

## 2. Pull the Docker image

```powershell
docker pull ghcr.io/pkbythebay29/local-usability-study-transcriber:latest
```

## 3. Download the Hugging Face model snapshot

Recommended one-liner:

```powershell
docker_download_model.bat
```

Important note:

- keep the whole directory
- do not replace it with a single `.gguf` file
- this path is specifically for `faster-whisper` inference

## 4. Export the Docker image for transfer

Use:

```powershell
docker_save_image_for_offline.bat
```

That writes:

```text
<transfer-root>\local-usability-study-transcriber-docker-latest.tar
```

## 5. Copy everything to the offline machine

Copy these items to removable storage and then to the offline machine:

- `<transfer-root>\local-usability-study-transcriber-docker-latest.tar`
- `<data-root>\models\faster-whisper-large-v3-turbo\`

Optional but useful:

- one or two MP4 test recordings
- a copy of this repository ZIP release for documentation and scripts

## 6. Load the image on the offline machine

```powershell
docker load -i <transfer-root>\local-usability-study-transcriber-docker-latest.tar
```

## 7. Place the model folder on the offline machine

Copy the downloaded Hugging Face model folder to:

```text
<data-root>\models\faster-whisper-large-v3-turbo\
```

## 8. Run the app offline

Set `HMI_TRANSCRIBER_DATA_ROOT` if needed, then use:

```powershell
docker_run_hmi_transcriber.bat
```

That launcher mounts:

- `<data-root>\workspace` to `/data/workspace`
- `<data-root>\models` to `/data/models`
- `<data-root>\temp` to `/data/temp`

It also sets the default inference model path to:

- `/data/models/faster-whisper-large-v3-turbo`

## 9. First offline verification

Before doing real work, test with one MP4 and confirm:

- the app opens at `http://localhost:8501`
- the `Home` page shows the expected model path
- the `New Job` page uses `faster-whisper`
- a transcript, Markdown file, PDF file, and manifest are generated

## Conda note

Conda is still the required path for development and test work in this repository, but it is no longer the recommended day-to-day runtime path for non-developer users.
