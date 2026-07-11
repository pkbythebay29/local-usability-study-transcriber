@echo off
setlocal

set "SCRIPT_DIR=%~dp0"
set "CONDA_EXE=E:\miniconda3\Scripts\conda.exe"
set "ENV_PATH=E:\conda-env\hmi-study-transcriber"
set "ENV_PYTHON=%ENV_PATH%\python.exe"

if exist "%CONDA_EXE%" (
    call "%CONDA_EXE%" run -p "%ENV_PATH%" streamlit run "%SCRIPT_DIR%app.py"
    exit /b %errorlevel%
)

if exist "%ENV_PYTHON%" (
    call "%ENV_PYTHON%" -m streamlit run "%SCRIPT_DIR%app.py"
    exit /b %errorlevel%
)

echo Neither Conda nor the copied environment python was found.
echo Expected one of:
echo   %CONDA_EXE%
echo   %ENV_PYTHON%
exit /b 1
