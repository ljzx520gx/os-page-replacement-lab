@echo off
chcp 65001 >nul
cd /d "%~dp0"
if not exist "dist\PageLab.jar" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "build.ps1"
)
java -jar "dist\PageLab.jar"
