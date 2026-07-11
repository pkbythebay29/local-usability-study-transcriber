# Quick Start

## Fastest path for normal users

If you are trying to use the tool and do not want to set up Conda, use the Docker path.

You need:

- Docker Desktop installed on Windows
- the public Docker image `ghcr.io/pkbythebay29/local-usability-study-transcriber:latest`
- the Hugging Face inference model snapshot for `large-v3-turbo`
- any folder you want to use for app data, for example `C:\Users\<you>\hmi-transcriber-data` or `D:\hmi-transcriber-data`

The scripts no longer require `E:`. By default they use:

- data root: `%USERPROFILE%\hmi-transcriber-data`
- transfer root: `%USERPROFILE%\Downloads\hmi-transcriber-transfer`

You can override those defaults with:

- `HMI_TRANSCRIBER_DATA_ROOT`
- `HMI_TRANSCRIBER_TRANSFER_ROOT`
- `HMI_TRANSCRIBER_MODEL_SUBDIR`

## 1. Pull the Docker image

```powershell
docker pull ghcr.io/pkbythebay29/local-usability-study-transcriber:latest
```

## 2. Choose your data folder

Example:

```powershell
set HMI_TRANSCRIBER_DATA_ROOT=D:\hmi-transcriber-data
```

If you skip this, the scripts use `%USERPROFILE%\hmi-transcriber-data`.

## 3. Download the model from Hugging Face

Recommended model alias:

- `large-v3-turbo`

In the `faster-whisper` build used by this app, that alias resolves to:

- Hugging Face repo: `mobiuslabsgmbh/faster-whisper-large-v3-turbo`

Recommended Windows command:

```powershell
docker_download_model.bat
```

Equivalent direct command:

```powershell
docker run --rm -v %HMI_TRANSCRIBER_DATA_ROOT%\models:/data/models ghcr.io/pkbythebay29/local-usability-study-transcriber:latest python scripts/download_hf_model.py --model-name large-v3-turbo --output-dir /data/models/faster-whisper-large-v3-turbo
```

What gets downloaded for inference use:

- `model.bin`
- `config.json`
- `tokenizer.json`
- `preprocessor_config.json`
- `vocabulary.*`

Important note:

- download the whole model folder, not a single file
- this app expects the `faster-whisper` / CTranslate2 layout above
- do not use a `.gguf` file for this path

## 4. Start the app

Recommended Windows command:

```powershell
docker_run_hmi_transcriber.bat
```

That launcher mounts these host folders under your chosen data root:

- `<data-root>\workspace`
- `<data-root>\models`
- `<data-root>\temp`

It also sets the container defaults so the app starts in inference-only offline mode and looks for:

- model path: `/data/models/faster-whisper-large-v3-turbo`
- ASR model name: `large-v3-turbo`
- diarization: `simple`

## 5. Open the UI

After the container starts, open:

- [http://localhost:8501](http://localhost:8501)

## 6. Process your first recording

Inside the app:

1. Open `New Job`
2. Upload an `MP4`
3. Enter a study title
4. Leave `ASR provider` as `faster-whisper`
5. Leave `ASR model` as `large-v3-turbo`
6. Leave `Diarization provider` as `simple`
7. Click `Start transcription`

## 7. Review and export

After processing finishes:

- open the `Review` page
- rename speakers
- edit transcript text
- exclude any segments you do not want exported
- click `Save edits and regenerate exports`

## 8. Find the outputs

Job outputs are written under:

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

## 9. Offline machine setup

On a connected machine:

1. Choose `HMI_TRANSCRIBER_DATA_ROOT`
2. Run `docker_download_model.bat`
3. Run `docker_save_image_for_offline.bat`
4. Copy these to removable storage:
   - `<data-root>\models\faster-whisper-large-v3-turbo\`
   - `<transfer-root>\local-usability-study-transcriber-docker-latest.tar`

On the offline machine:

1. Load the image:

```powershell
docker load -i <transfer-root>\local-usability-study-transcriber-docker-latest.tar
```

2. Copy the model folder under your chosen data root:

```text
<data-root>\models\faster-whisper-large-v3-turbo\
```

3. Set `HMI_TRANSCRIBER_DATA_ROOT` if needed, then run:

```powershell
docker_run_hmi_transcriber.bat
```

## 10. Conda path for developers

The Conda environment is still the supported development and test path for this repository. The launcher is now flexible here too.

Default variables:

- `HMI_TRANSCRIBER_CONDA_EXE=%USERPROFILE%\miniconda3\Scripts\conda.exe`
- `HMI_TRANSCRIBER_ENV_PATH=%USERPROFILE%\hmi-transcriber-conda\hmi-study-transcriber`

Example:

```powershell
set HMI_TRANSCRIBER_CONDA_EXE=D:\miniconda3\Scripts\conda.exe
set HMI_TRANSCRIBER_ENV_PATH=D:\conda-env\hmi-study-transcriber
```

Then run:

```powershell
start_hmi_transcriber.bat
```
