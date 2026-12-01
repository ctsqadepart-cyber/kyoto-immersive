@echo off
chcp 65001 >nul
REM 京都沉浸式旅遊：本機預覽（需安裝 Python 3，不需任何套件）
cd /d "%~dp0"
start "" http://127.0.0.1:8960/
py -3 tools\serve.py 8960
if errorlevel 1 python tools\serve.py 8960
pause
