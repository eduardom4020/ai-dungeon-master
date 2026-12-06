@echo off
rem play: see README.md. Runs scripts\play.ps1 (works from any folder).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\play.ps1" %*
if errorlevel 1 pause
