@echo off
echo Starting DeepSeek proxy on port 9999...
cd /d %~dp0
python deepseek-proxy.py
pause
