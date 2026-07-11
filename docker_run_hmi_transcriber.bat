@echo off
setlocal

set "IMAGE=ghcr.io/pkbythebay29/local-usability-study-transcriber:latest"
if not defined HMI_TRANSCRIBER_DOCKER_EXE (
  if exist "C:\Program Files\Docker\Docker\resources\bin\docker.exe" (
    set "HMI_TRANSCRIBER_DOCKER_EXE=C:\Program Files\Docker\Docker\resources\bin\docker.exe"
  ) else (
    set "HMI_TRANSCRIBER_DOCKER_EXE=docker"
  )
)
if not defined HMI_TRANSCRIBER_DATA_ROOT set "HMI_TRANSCRIBER_DATA_ROOT=%USERPROFILE%\hmi-transcriber-data"
if "%~1"=="" (
  set "HMI_TRANSCRIBER_MODEL_PROVIDER=ark-asr-transformers"
) else (
  set "HMI_TRANSCRIBER_MODEL_PROVIDER=%~1"
)
if "%~2"=="" (
  set "HMI_TRANSCRIBER_MODEL_NAME=AutoArk-AI/ARK-ASR-3B"
) else (
  set "HMI_TRANSCRIBER_MODEL_NAME=%~2"
)
if "%~3"=="" (
  set "HMI_TRANSCRIBER_MODEL_SUBDIR=ARK-ASR-3B"
) else (
  set "HMI_TRANSCRIBER_MODEL_SUBDIR=%~3"
)
set "WORKSPACE_ROOT=%HMI_TRANSCRIBER_DATA_ROOT%\workspace"
set "MODEL_ROOT=%HMI_TRANSCRIBER_DATA_ROOT%\models"
set "TEMP_ROOT=%HMI_TRANSCRIBER_DATA_ROOT%\temp"

if not exist "%WORKSPACE_ROOT%" mkdir "%WORKSPACE_ROOT%"
if not exist "%MODEL_ROOT%" mkdir "%MODEL_ROOT%"
if not exist "%TEMP_ROOT%" mkdir "%TEMP_ROOT%"

"%HMI_TRANSCRIBER_DOCKER_EXE%" run --rm -p 8501:8501 ^
  -e HMI_TRANSCRIBER_DATA_ROOT=/data ^
  -e HMI_TRANSCRIBER_WORKSPACE_ROOT=/data/workspace ^
  -e HMI_TRANSCRIBER_MODEL_STORAGE_PATH=/data/models ^
  -e HMI_TRANSCRIBER_TEMP_ROOT=/data/temp ^
  -e HMI_TRANSCRIBER_MODEL_SUBDIR=%HMI_TRANSCRIBER_MODEL_SUBDIR% ^
  -e HMI_TRANSCRIBER_OFFLINE_MODE=true ^
  -e HMI_TRANSCRIBER_DEFAULT_ASR_PROVIDER=%HMI_TRANSCRIBER_MODEL_PROVIDER% ^
  -e HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_NAME=%HMI_TRANSCRIBER_MODEL_NAME% ^
  -e HMI_TRANSCRIBER_DEFAULT_ASR_MODEL_PATH=/data/models/%HMI_TRANSCRIBER_MODEL_SUBDIR% ^
  -e HMI_TRANSCRIBER_DEFAULT_ASR_DEVICE=cpu ^
  -e HMI_TRANSCRIBER_DEFAULT_ASR_COMPUTE_TYPE=auto ^
  -e HMI_TRANSCRIBER_DEFAULT_DIARIZATION_PROVIDER=simple ^
  -v "%WORKSPACE_ROOT%:/data/workspace" ^
  -v "%MODEL_ROOT%:/data/models" ^
  -v "%TEMP_ROOT%:/data/temp" ^
  "%IMAGE%"

exit /b %errorlevel%
