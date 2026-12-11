@echo off
chcp 65001 > nul
cd /d "%~dp0.."
python collector\local_update.py >> collector\local_log.txt 2>&1
