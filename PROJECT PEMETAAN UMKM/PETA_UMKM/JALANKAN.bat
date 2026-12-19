@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Membuat virtual environment...
    py -m venv .venv
    if errorlevel 1 python -m venv .venv
)
call ".venv\Scripts\activate.bat"
echo Memastikan library tersedia...
python -m pip install -r requirements.txt
if errorlevel 1 goto error
python main.py
goto end
:error
echo Instalasi gagal. Periksa koneksi internet dan versi Python.
pause
:end
