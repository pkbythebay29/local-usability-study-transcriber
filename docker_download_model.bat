@echo off
setlocal

set "IMAGE=ghcr.io/pkbythebay29/local-usability-study-transcriber:latest"
set "MODEL_ROOT=E:\Models\hmi-transcriber"
set "MODEL_DIR=%MODEL_ROOT%\faster-whisper-large-v3-turbo"

if not exist "%MODEL_ROOT%" mkdir "%MODEL_ROOT%"

docker run --rm ^
  -v "%MODEL_ROOT%:/data/models" ^
  "%IMAGE%" ^
  python scripts/download_hf_model.py --model-name large-v3-turbo --output-dir /data/models/faster-whisper-large-v3-turbo

exit /b %errorlevel%
