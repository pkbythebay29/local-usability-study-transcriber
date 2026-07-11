# Quick Start

## Fastest path for normal users

If you are trying to use the tool and do not want to set up Conda, use the Docker path.

You need:

- Docker Desktop installed on Windows
- the public Docker image `ghcr.io/pkbythebay29/local-usability-study-transcriber:latest`
- the Hugging Face inference model snapshot for `large-v3-turbo`
- an `E:` drive for workspace, temp files, and models

## 1. Pull the Docker image

```powershell
docker pull ghcr.io/pkbythebay29/local-usability-study-transcriber:latest
```

## 2. Download the model from Hugging Face

Recommended model alias:

- `large-v3-turbo`

In the `faster-whisper` build used by this app, that alias resolves to:

- Hugging Face repo: `mobiuslabsgmbh/faster-whisper-large-v3-turbo`

Recommended Windows command:

```powershell
docker run --rm -v E:\Models\hmi-transcriber:/data/models ghcr.io/pkbythebay29/local-usability-study-transcriber:latest python scripts/download_hf_model.py --model-name large-v3-turbo --output-dir /data/models/faster-whisper-large-v3-turbo
```

Or just run:

```powershell
docker_download_model.bat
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

## 3. Start the app

Recommended Windows command:

```powershell
docker_run_hmi_transcriber.bat
```

That launcher mounts these host folders:

- `E:\speech-to-text-local\workspace`
- `E:\Models\hmi-transcriber`
- `E:\Cache\speech-to-text-local`

It also sets the container defaults so the app starts in inference-only offline mode and looks for:

- model path: `/data/models/faster-whisper-large-v3-turbo`
- ASR model name: `large-v3-turbo`
- diarization: `simple`

## 4. Open the UI

After the container starts, open:

- [http://localhost:8501](http://localhost:8501)

## 5. Process your first recording

Inside the app:

1. Open `New Job`
2. Upload an `MP4`
3. Enter a study title
4. Leave `ASR provider` as `faster-whisper`
5. Leave `ASR model` as `large-v3-turbo`
6. Leave `Diarization provider` as `simple`
7. Click `Start transcription`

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

## 8. Offline machine setup

On a connected machine:

1. Pull the Docker image
2. Run `docker_download_model.bat`
3. Run `docker_save_image_for_offline.bat`
4. Copy these to removable storage:
   - `E:\Models\hmi-transcriber\faster-whisper-large-v3-turbo\`
   - `E:\transfer\local-usability-study-transcriber-docker-latest.tar`

On the offline machine:

1. Load the image:

```powershell
docker load -i E:\transfer\local-usability-study-transcriber-docker-latest.tar
```

2. Copy the model folder to:

```text
E:\Models\hmi-transcriber\faster-whisper-large-v3-turbo\
```

3. Run:

```powershell
docker_run_hmi_transcriber.bat
```

## 9. Conda path for developers

The Conda environment is still the supported development and test path for this repository:

```powershell
E:\miniconda3\Scripts\conda.exe env update -p E:\conda-env\hmi-study-transcriber -f environment.yml
```

Use that path if you are developing the app itself rather than just using it.
