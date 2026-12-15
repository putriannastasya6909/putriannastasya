@echo off
setlocal
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Membuat virtual environment...
    python -m venv .venv
    if errorlevel 1 (
        echo Gagal membuat .venv. Pastikan Python sudah terpasang dan perintah python dikenali.
        pause
        exit /b 1
    )
)

echo Memeriksa dan memasang library aplikasi...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo Instalasi library gagal.
    pause
    exit /b 1
)

echo Menjalankan SIP-BANSOS...
".venv\Scripts\python.exe" main.py
pause
