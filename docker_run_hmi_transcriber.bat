@echo off
setlocal

set "IMAGE=ghcr.io/pkbythebay29/local-usability-study-transcriber:latest"
set "WORKSPACE_ROOT=E:\speech-to-text-local\workspace"
set "MODEL_ROOT=E:\Models\hmi-transcriber"
set "TEMP_ROOT=E:\Cache\speech-to-text-local"

if not exist "%WORKSPACE_ROOT%" mkdir "%WORKSPACE_ROOT%"
if not exist "%MODEL_ROOT%" mkdir "%MODEL_ROOT%"
if not exist "%TEMP_ROOT%" mkdir "%TEMP_ROOT%"

docker run --rm -p 8501:8501 ^
  -e HMI_TRANSCRIBER_WORKSPACE_ROOT=/data/workspace ^
  -e HMI_TRANSCRIBER_MODEL_STORAGE_PATH=/data/models ^
  -e HMI_TRANSCRIBER_TEMP_ROOT=/data/temp ^
  -e HMI_TRANSCRIBER_OFFLINE_MODE=true ^
  -e HMI_TRANSCRIBER_DEFAULT_ASR_PROVIDER=faster-whisper ^
  -e HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_NAME=large-v3-turbo ^
  -e HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_PATH=/data/models/faster-whisper-large-v3-turbo ^
  -e HMI_TRANSCRIBER_DEFAULT_ASR_DEVICE=cpu ^
  -e HMI_TRANSCRIBER_DEFAULT_ASR_COMPUTE_TYPE=int8 ^
  -e HMI_TRANSCRIBER_DEFAULT_DIARIZATION_PROVIDER=simple ^
  -v "%WORKSPACE_ROOT%:/data/workspace" ^
  -v "%MODEL_ROOT%:/data/models" ^
  -v "%TEMP_ROOT%:/data/temp" ^
  "%IMAGE%"

exit /b %errorlevel%
