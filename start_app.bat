@echo off
cd /d "%~dp0"
echo Starting PathForge AI - Learning Path Generator...
python check_setup.py
echo Launching Gradio Studio at http://127.0.0.1:7860 ...
python app.py
pause
