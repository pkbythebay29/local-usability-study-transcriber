@echo off
setlocal

set "SCRIPT_DIR=%~dp0"
if not defined HMI_TRANSCRIBER_CONDA_EXE set "HMI_TRANSCRIBER_CONDA_EXE=%USERPROFILE%\miniconda3\Scripts\conda.exe"
if not defined HMI_TRANSCRIBER_ENV_PATH set "HMI_TRANSCRIBER_ENV_PATH=%USERPROFILE%\hmi-transcriber-conda\hmi-study-transcriber"
set "ENV_PYTHON=%HMI_TRANSCRIBER_ENV_PATH%\python.exe"

if exist "%HMI_TRANSCRIBER_CONDA_EXE%" (
    call "%HMI_TRANSCRIBER_CONDA_EXE%" run -p "%HMI_TRANSCRIBER_ENV_PATH%" streamlit run "%SCRIPT_DIR%app.py"
    exit /b %errorlevel%
)

if exist "%ENV_PYTHON%" (
    call "%ENV_PYTHON%" -m streamlit run "%SCRIPT_DIR%app.py"
    exit /b %errorlevel%
)

echo Neither Conda nor the copied environment python was found.
echo Set HMI_TRANSCRIBER_CONDA_EXE and HMI_TRANSCRIBER_ENV_PATH if you keep them elsewhere.
echo Expected one of:
echo   %HMI_TRANSCRIBER_CONDA_EXE%
echo   %ENV_PYTHON%
exit /b 1
