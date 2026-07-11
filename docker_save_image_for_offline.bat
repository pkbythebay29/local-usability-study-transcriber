@echo off
setlocal

set "IMAGE=ghcr.io/pkbythebay29/local-usability-study-transcriber:latest"
if not defined HMI_TRANSCRIBER_TRANSFER_ROOT set "HMI_TRANSCRIBER_TRANSFER_ROOT=%USERPROFILE%\Downloads\hmi-transcriber-transfer"
set "OUTPUT_DIR=%HMI_TRANSCRIBER_TRANSFER_ROOT%"
set "OUTPUT_FILE=%OUTPUT_DIR%\local-usability-study-transcriber-docker-latest.tar"

if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

docker pull "%IMAGE%"
docker save -o "%OUTPUT_FILE%" "%IMAGE%"

exit /b %errorlevel%
