@echo off
setlocal
cd /d "%~dp0"

set "HTML_URL=file:///%CD:\=/%/dist/Vondera_Companion.html"
set "CHROME=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
set "CHROME86=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"
set "EDGE=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
set "EDGE64=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"

if exist "%CHROME%" (
    start "" "%CHROME%" --app="%HTML_URL%" --window-size=475,700
    exit /b 0
)
if exist "%CHROME86%" (
    start "" "%CHROME86%" --app="%HTML_URL%" --window-size=475,700
    exit /b 0
)
if exist "%EDGE64%" (
    start "" "%EDGE64%" --app="%HTML_URL%" --window-size=475,700
    exit /b 0
)
if exist "%EDGE%" (
    start "" "%EDGE%" --app="%HTML_URL%" --window-size=475,700
    exit /b 0
)

start "" "dist\Vondera_Companion.html"
