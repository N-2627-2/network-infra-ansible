@echo off
title SecureChain GNS3 Auto-Deployer
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0deploy_windows.ps1"
echo.
pause
