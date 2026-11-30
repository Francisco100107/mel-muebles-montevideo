@echo off
rem Vuelve a publicar la carpeta sitio\ en https://mel-muebles-montevideo.vercel.app
rem Usa Node.js portable y la sesion de Vercel ya iniciada en esta computadora.
set "PATH=%LOCALAPPDATA%\Programs\node-v26.13.1-win-x64;%PATH%"
set VERCEL_TELEMETRY_DISABLED=1
cd /d "%~dp0sitio"
call npx --yes vercel@latest deploy --prod --yes
pause
