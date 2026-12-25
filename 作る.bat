@echo off
chcp 65001 >nul
setlocal
if not exist "%~dp0env\Scripts\python.exe" (
  echo まだ準備ができていません。先に「はじめに.bat」を実行してください。
  pause
  exit /b 1
)
"%~dp0env\Scripts\python.exe" -X utf8 "%~dp0プログラム\run.py" %*
set "RC=%errorlevel%"
if "%~1"=="" pause
exit /b %RC%
