# Offline Deployment Guide

## Goal

Prepare an inference-only setup on a connected Windows machine, move it to a Windows machine with no internet access, and run the app fully offline.

## Default offline configuration

The default offline path uses:

- provider: `ark-asr-transformers`
- Hugging Face repo: `AutoArk-AI/ARK-ASR-3B`
- local model folder: `<data-root>\models\ARK-ASR-3B`

Model pages:

- [https://huggingface.co/AutoArk-AI/ARK-ASR-3B](https://huggingface.co/AutoArk-AI/ARK-ASR-3B)
- [https://huggingface.co/AutoArk-AI/ARK-ASR-3B/tree/main](https://huggingface.co/AutoArk-AI/ARK-ASR-3B/tree/main)

## Pick your data folder

Choose any base folder you want for app data. Examples:

- `C:\Users\<you>\hmi-transcriber-data`
- `D:\hmi-transcriber-data`
- `D:\speech\study-transcriber`

Set it before running the helper scripts:

```powershell
set HMI_TRANSCRIBER_DATA_ROOT=D:\hmi-transcriber-data
```

The helper scripts use these subfolders:

```text
<data-root>\models\
<data-root>\workspace\
<data-root>\temp\
```

## 1. On the connected PC, get the runtime you want

Docker runtime:

```powershell
docker pull ghcr.io/pkbythebay29/local-usability-study-transcriber:latest
```

Conda runtime:

```powershell
conda env update -p D:\conda-env\hmi-study-transcriber -f environment.yml
set HMI_TRANSCRIBER_CONDA_EXE=D:\miniconda3\Scripts\conda.exe
set HMI_TRANSCRIBER_ENV_PATH=D:\conda-env\hmi-study-transcriber
```

## 2. On the connected PC, download the default model

Docker helper:

```powershell
docker_download_model.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

Conda helper:

```powershell
download_model_conda.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

That creates:

```text
<data-root>\models\ARK-ASR-3B\
```

Important files in that folder include:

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

## 3. If you are using Docker, save the image for transfer

```powershell
docker_save_image_for_offline.bat
```

That creates:

```text
%USERPROFILE%\Downloads\hmi-transcriber-transfer\local-usability-study-transcriber-docker-latest.tar
```

## 4. Copy the required artifacts to removable media

Always copy:

- `<data-root>\models\ARK-ASR-3B\`

If using Docker on the offline machine, also copy:

- `%USERPROFILE%\Downloads\hmi-transcriber-transfer\local-usability-study-transcriber-docker-latest.tar`

If using Conda on the offline machine, also copy the prepared Conda installation or build it there from your transferred package cache and environment files.

## 5. On the air-gapped PC, place the model folder

Copy the model into:

```text
<data-root>\models\ARK-ASR-3B\
```

## 6. On the air-gapped PC, start the runtime

Docker path:

1. Load the image:

```powershell
docker load -i %USERPROFILE%\Downloads\hmi-transcriber-transfer\local-usability-study-transcriber-docker-latest.tar
```

2. Start the app:

```powershell
docker_run_hmi_transcriber.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

Conda path:

1. Set your environment variables:

```powershell
set HMI_TRANSCRIBER_CONDA_EXE=D:\miniconda3\Scripts\conda.exe
set HMI_TRANSCRIBER_ENV_PATH=D:\conda-env\hmi-study-transcriber
set HMI_TRANSCRIBER_DATA_ROOT=D:\hmi-transcriber-data
```

2. Start the app:

```powershell
start_hmi_transcriber.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

That is enough for the pipeline to use the copied ARK model folder.

## 7. How to swap models later

The swap pattern stays the same:

1. Download the new model on a connected PC.
2. Copy the whole model folder to `<data-root>\models\<folder-name>\` on the offline PC.
3. Start the matching launcher with the matching provider, model name, and folder name.

### Faster-whisper example

On the connected PC:

```powershell
docker_download_model.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
```

or:

```powershell
download_model_conda.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
```

Copy this folder to the offline PC:

```text
<data-root>\models\faster-whisper-large-v3-turbo\
```

Run one of these on the offline PC:

```powershell
docker_run_hmi_transcriber.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
```

```powershell
start_hmi_transcriber.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
```

### Another Hugging Face ARK-style repo

On the connected PC:

```powershell
docker_download_model.bat ark-asr-transformers <hugging-face-repo> <folder-name>
```

or:

```powershell
download_model_conda.bat ark-asr-transformers <hugging-face-repo> <folder-name>
```

Copy the resulting folder to:

```text
<data-root>\models\<folder-name>\
```

Then run one of these on the offline PC:

```powershell
docker_run_hmi_transcriber.bat ark-asr-transformers <hugging-face-repo> <folder-name>
```

```powershell
start_hmi_transcriber.bat ark-asr-transformers <hugging-face-repo> <folder-name>
```

## 8. First verification on the offline PC

Before doing real work, confirm:

- the app opens at `http://localhost:8501`
- the Home page shows the provider and model you expect
- a test MP4 completes
- transcript JSON, Markdown, PDF, and manifest are created
