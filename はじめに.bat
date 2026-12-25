@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"
echo == 放課後シアター キット: はじめの準備 ==
echo Python の部品（numpy / opencv / pillow / imageio-ffmpeg）を、このフォルダーの env に入れます。
echo インターネットから、PyPI（pypi.org）の配布物を 約 110MB ダウンロードします（入れたあとは 約 300MB）。
echo.
set "PY="
py -3.12 -c "import sys" >nul 2>nul && set "PY=py -3.12"
if not defined PY py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul && set "PY=python"
if not defined PY (
  echo Python が見つかりません。
  echo https://www.python.org/downloads/windows/ から Python 3.12 を入れてから、もう一度実行してください。
  echo （インストールの画面で「Add python.exe to PATH」に印を付けてください）
  pause
  exit /b 1
)
if not exist "env\Scripts\python.exe" (
  echo [1/2] env を作っています...
  %PY% -m venv env
)
if not exist "env\Scripts\python.exe" (
  echo env を作れませんでした。
  pause
  exit /b 1
)
echo [2/2] 部品を入れています（数分かかります）...
"env\Scripts\python.exe" -m pip install --disable-pip-version-check -r "プログラム\requirements.txt"
if errorlevel 1 (
  echo.
  echo 部品を入れられませんでした。上のメッセージを確かめてください。
  echo （Python 3.12 以外では、同じ版の部品がないことがあります。そのときは プログラム\requirements.txt の「==」を「^>=」に書きかえて、もう一度）
  pause
  exit /b 1
)
echo.
"env\Scripts\python.exe" -X utf8 "プログラム\run.py" doctor
echo.
echo 準備ができました。「作る.bat s01」で、見本の動画を作れます。
pause
