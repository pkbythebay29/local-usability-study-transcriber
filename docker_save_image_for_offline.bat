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
if not defined HMI_TRANSCRIBER_TRANSFER_ROOT set "HMI_TRANSCRIBER_TRANSFER_ROOT=%USERPROFILE%\Downloads\hmi-transcriber-transfer"
set "OUTPUT_DIR=%HMI_TRANSCRIBER_TRANSFER_ROOT%"
set "OUTPUT_FILE=%OUTPUT_DIR%\local-usability-study-transcriber-docker-latest.tar"

if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

"%HMI_TRANSCRIBER_DOCKER_EXE%" pull "%IMAGE%"
"%HMI_TRANSCRIBER_DOCKER_EXE%" save -o "%OUTPUT_FILE%" "%IMAGE%"

exit /b %errorlevel%
