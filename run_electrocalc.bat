@echo off
REM ElectroCalc Pro launcher (Windows 10/11)
cd /d "%~dp0"
python -m pip install -r requirements.txt
python app.py
