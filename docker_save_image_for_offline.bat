@echo off
setlocal

set "IMAGE=ghcr.io/pkbythebay29/local-usability-study-transcriber:latest"
set "OUTPUT_DIR=E:\transfer"
set "OUTPUT_FILE=%OUTPUT_DIR%\local-usability-study-transcriber-docker-latest.tar"

if not exist "%OUTPUT_DIR%" mkdir "%OUTPUT_DIR%"

docker pull "%IMAGE%"
docker save -o "%OUTPUT_FILE%" "%IMAGE%"

exit /b %errorlevel%
