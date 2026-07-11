@echo off
setlocal

set "CONDA_EXE=E:\miniconda3\Scripts\conda.exe"
set "ENV_PATH=E:\conda-env\hmi-study-transcriber"

if not exist "%CONDA_EXE%" (
    echo Conda executable not found at %CONDA_EXE%.
    exit /b 1
)

call "%CONDA_EXE%" run -p "%ENV_PATH%" streamlit run app.py
exit /b %errorlevel%