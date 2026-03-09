@echo off
echo Starting JARVIS Voice AI...
cd /d "%~dp0"
call venv\Scripts\activate.bat
python jarvis_voice_gui.py
pause
