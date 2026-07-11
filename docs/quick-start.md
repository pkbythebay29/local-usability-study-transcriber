# Quick Start

## Goal

Get the app running on Windows with the default local ASR model:

- provider: `ark-asr-transformers`
- Hugging Face repo: `AutoArk-AI/ARK-ASR-3B`
- local model folder: `<data-root>\models\ARK-ASR-3B`

If you want a different model later, the swap flow is the same:

1. Download the model on a connected PC.
2. Copy the whole model folder to the ASR machine.
3. Start the app with the matching provider, model name, and folder name.

## 1. Pick your app data folder

Choose any folder you want. Examples:

- `C:\Users\<you>\hmi-transcriber-data`
- `D:\hmi-transcriber-data`
- `D:\speech\study-transcriber`

Set it once in the shell you are using:

```powershell
set HMI_TRANSCRIBER_DATA_ROOT=D:\hmi-transcriber-data
```

If you skip this, the scripts use:

```text
%USERPROFILE%\hmi-transcriber-data
```

The app will use these subfolders automatically:

```text
<data-root>\models\
<data-root>\workspace\
<data-root>\temp\
```

## 2. Decide how you want to run the app

Normal user path:

- Docker Desktop

Developer or no-Docker path:

- Conda

## 3. Docker quick start

### 3.1 Make sure Docker Desktop is running

Open Docker Desktop and wait until it shows that Docker is running.

### 3.2 Pull the runtime image on the connected PC

```powershell
docker pull ghcr.io/pkbythebay29/local-usability-study-transcriber:latest
```

### 3.3 Download the default model on the connected PC

Default model page:

- [https://huggingface.co/AutoArk-AI/ARK-ASR-3B](https://huggingface.co/AutoArk-AI/ARK-ASR-3B)
- [https://huggingface.co/AutoArk-AI/ARK-ASR-3B/tree/main](https://huggingface.co/AutoArk-AI/ARK-ASR-3B/tree/main)

Fastest path:

```powershell
docker_download_model.bat
```

Explicit path:

```powershell
docker_download_model.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

That creates:

```text
<data-root>\models\ARK-ASR-3B\
```

Important files inside that folder include:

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

### 3.4 Start the app with the default model

```powershell
docker_run_hmi_transcriber.bat
```

Explicit path:

```powershell
docker_run_hmi_transcriber.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

Then open:

- [http://localhost:8501](http://localhost:8501)

## 4. Conda quick start

### 4.1 Create or update the Conda environment

```powershell
conda env update -p D:\conda-env\hmi-study-transcriber -f environment.yml
```

### 4.2 Point the launcher at your Conda install

```powershell
set HMI_TRANSCRIBER_CONDA_EXE=D:\miniconda3\Scripts\conda.exe
set HMI_TRANSCRIBER_ENV_PATH=D:\conda-env\hmi-study-transcriber
set HMI_TRANSCRIBER_DATA_ROOT=D:\hmi-transcriber-data
```

### 4.3 Download the default model

```powershell
download_model_conda.bat
```

Explicit path:

```powershell
download_model_conda.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

### 4.4 Start the app

```powershell
start_hmi_transcriber.bat
```

Explicit path:

```powershell
start_hmi_transcriber.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

Then open:

- [http://localhost:8501](http://localhost:8501)

## 5. Process your first recording

Inside the app:

1. Open `New Job`.
2. Upload an `MP4`.
3. Enter a study title.
4. Leave `ASR provider` as `ark-asr-transformers`.
5. Leave `ASR model` as `AutoArk-AI/ARK-ASR-3B`.
6. Leave `Diarization provider` as `simple`.
7. Click `Start transcription`.

## 6. Where the outputs go

Outputs are written under:

```text
<data-root>\workspace\<job-id>\
```

Important files:

- `audio\original_extracted.wav`
- `audio\cleaned.wav`
- `outputs\transcript.json`
- `outputs\transcript.md`
- `outputs\transcript.pdf`
- `outputs\manifest.json`

## 7. How to swap models

The same three-part pattern works for both Docker and Conda:

1. Download the new model on a connected PC.
2. Copy the whole model folder to `<data-root>\models\<folder-name>\` on the ASR machine.
3. Launch with the matching provider, model name, and folder name.

### 7.1 Keep using the default ARK model

Docker:

```powershell
docker_download_model.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
docker_run_hmi_transcriber.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

Conda:

```powershell
download_model_conda.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
start_hmi_transcriber.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

### 7.2 Switch to faster-whisper large-v3-turbo

Connected PC, Docker path:

```powershell
docker_download_model.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
```

Connected PC, Conda path:

```powershell
download_model_conda.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
```

Copy this folder to the ASR machine:

```text
<data-root>\models\faster-whisper-large-v3-turbo\
```

Run it on the ASR machine with Docker:

```powershell
docker_run_hmi_transcriber.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
```

Run it on the ASR machine with Conda:

```powershell
start_hmi_transcriber.bat faster-whisper large-v3-turbo faster-whisper-large-v3-turbo
```

If you want the app to remember that choice, open `Settings` and save:

- `Active ASR provider`: `faster-whisper`
- `Active ASR model name`: `large-v3-turbo`
- `Active ASR model path`: `<data-root>\models\faster-whisper-large-v3-turbo`

### 7.3 Switch to a different Hugging Face ARK-style repo

On the connected PC, Docker path:

```powershell
docker_download_model.bat ark-asr-transformers <hugging-face-repo> <folder-name>
```

On the connected PC, Conda path:

```powershell
download_model_conda.bat ark-asr-transformers <hugging-face-repo> <folder-name>
```

Copy the folder to:

```text
<data-root>\models\<folder-name>\
```

Then run either:

```powershell
docker_run_hmi_transcriber.bat ark-asr-transformers <hugging-face-repo> <folder-name>
```

or:

```powershell
start_hmi_transcriber.bat ark-asr-transformers <hugging-face-repo> <folder-name>
```

## 8. Offline transfer checklist

On the connected PC:

1. Pull the Docker image if you plan to use Docker.
2. Download the model folder you want.
3. If you plan to use Docker on the air-gapped PC, run `docker_save_image_for_offline.bat`.
4. Copy the model folder to removable media.
5. Copy the Docker `.tar` file too if you plan to use Docker.

On the air-gapped PC:

1. Copy the model folder into `<data-root>\models\<folder-name>\`.
2. If using Docker, run `docker load -i <path-to-tar-file>`.
3. Start the app with the matching launcher command.

## 9. Manual fallback if you do not want to use the helpers

For the default model, manually download the folder contents from:

- [https://huggingface.co/AutoArk-AI/ARK-ASR-3B/tree/main](https://huggingface.co/AutoArk-AI/ARK-ASR-3B/tree/main)

Place the files under:

```text
<data-root>\models\ARK-ASR-3B\
```

Then run either:

```powershell
docker_run_hmi_transcriber.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```

or:

```powershell
start_hmi_transcriber.bat ark-asr-transformers AutoArk-AI/ARK-ASR-3B ARK-ASR-3B
```
