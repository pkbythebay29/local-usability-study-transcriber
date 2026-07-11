@echo off
setlocal

set "IMAGE=ghcr.io/pkbythebay29/local-usability-study-transcriber:latest"
if not defined HMI_TRANSCRIBER_DATA_ROOT set "HMI_TRANSCRIBER_DATA_ROOT=%USERPROFILE%\hmi-transcriber-data"
if not defined HMI_TRANSCRIBER_MODEL_SUBDIR set "HMI_TRANSCRIBER_MODEL_SUBDIR=faster-whisper-large-v3-turbo"
set "MODEL_ROOT=%HMI_TRANSCRIBER_DATA_ROOT%\models"
set "MODEL_DIR=%MODEL_ROOT%\%HMI_TRANSCRIBER_MODEL_SUBDIR%"

if not exist "%MODEL_ROOT%" mkdir "%MODEL_ROOT%"

docker run --rm ^
  -v "%MODEL_ROOT%:/data/models" ^
  "%IMAGE%" ^
  python scripts/download_hf_model.py --model-name large-v3-turbo --output-dir "/data/models/%HMI_TRANSCRIBER_MODEL_SUBDIR%"

exit /b %errorlevel%
