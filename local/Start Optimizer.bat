@echo off
cd /d "%~dp0"
start "Bonus Bet Optimizer" /min python optimizer_server.py
timeout /t 2 /nobreak >nul
start "" http://localhost:8765
