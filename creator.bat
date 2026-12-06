@echo off
rem creator: see README.md. Runs scripts\creator.ps1 (works from any folder).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\creator.ps1" %*
if errorlevel 1 pause
