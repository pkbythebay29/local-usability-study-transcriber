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
set "MODEL_ROOT=%HMI_TRANSCRIBER_DATA_ROOT%\models"

if not exist "%MODEL_ROOT%" mkdir "%MODEL_ROOT%"

"%HMI_TRANSCRIBER_DOCKER_EXE%" run --rm ^
  -v "%MODEL_ROOT%:/data/models" ^
  "%IMAGE%" ^
  python scripts/download_hf_model.py --provider "%HMI_TRANSCRIBER_MODEL_PROVIDER%" --model-name "%HMI_TRANSCRIBER_MODEL_NAME%" --model-subdir "%HMI_TRANSCRIBER_MODEL_SUBDIR%" --output-dir "/data/models/%HMI_TRANSCRIBER_MODEL_SUBDIR%"

exit /b %errorlevel%
