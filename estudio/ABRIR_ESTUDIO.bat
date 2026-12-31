@echo off
chcp 65001 > nul
title Estudio PopDocs
cd /d "%~dp0.."
set PY=.venv\Scripts\python.exe
if not exist "%PY%" set PY=F:\Projeto IA\.venv_omni\Scripts\python.exe
if not exist "%PY%" set PY=python
"%PY%" -X utf8 estudio\servidor.py
pause
