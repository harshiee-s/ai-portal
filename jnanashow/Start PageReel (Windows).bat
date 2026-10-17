@echo off
title PageReel Voice
cd /d "%~dp0"
where py >nul 2>nul && (py -3 pagereel_voice.py) || (python pagereel_voice.py)
if errorlevel 1 (
  echo.
  echo Python is needed. Install it free from https://www.python.org/downloads/ ^(tick "Add Python to PATH"^), then double-click this file again.
  pause
)
