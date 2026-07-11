@echo off
setlocal

set "SCRIPT_DIR=%~dp0"
if not defined HMI_TRANSCRIBER_CONDA_EXE set "HMI_TRANSCRIBER_CONDA_EXE=%USERPROFILE%\miniconda3\Scripts\conda.exe"
if not defined HMI_TRANSCRIBER_ENV_PATH set "HMI_TRANSCRIBER_ENV_PATH=%USERPROFILE%\hmi-transcriber-conda\hmi-study-transcriber"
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
set "ENV_PYTHON=%HMI_TRANSCRIBER_ENV_PATH%\python.exe"

if not exist "%MODEL_ROOT%" mkdir "%MODEL_ROOT%"

if exist "%HMI_TRANSCRIBER_CONDA_EXE%" (
    call "%HMI_TRANSCRIBER_CONDA_EXE%" run -p "%HMI_TRANSCRIBER_ENV_PATH%" python "%SCRIPT_DIR%scripts\download_hf_model.py" --provider "%HMI_TRANSCRIBER_MODEL_PROVIDER%" --model-name "%HMI_TRANSCRIBER_MODEL_NAME%" --model-subdir "%HMI_TRANSCRIBER_MODEL_SUBDIR%" --output-dir "%MODEL_ROOT%\%HMI_TRANSCRIBER_MODEL_SUBDIR%"
    exit /b %errorlevel%
)

if exist "%ENV_PYTHON%" (
    call "%ENV_PYTHON%" "%SCRIPT_DIR%scripts\download_hf_model.py" --provider "%HMI_TRANSCRIBER_MODEL_PROVIDER%" --model-name "%HMI_TRANSCRIBER_MODEL_NAME%" --model-subdir "%HMI_TRANSCRIBER_MODEL_SUBDIR%" --output-dir "%MODEL_ROOT%\%HMI_TRANSCRIBER_MODEL_SUBDIR%"
    exit /b %errorlevel%
)

echo Neither Conda nor the copied environment python was found.
echo Set HMI_TRANSCRIBER_CONDA_EXE and HMI_TRANSCRIBER_ENV_PATH if you keep them elsewhere.
echo Expected one of:
echo   %HMI_TRANSCRIBER_CONDA_EXE%
echo   %ENV_PYTHON%
exit /b 1
