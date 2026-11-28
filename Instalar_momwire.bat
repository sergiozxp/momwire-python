@echo off
setlocal
cd /d "%~dp0"
set PYTHONDONTWRITEBYTECODE=1
echo Instalador de momwire para Windows
echo.
if not exist ".venv\Scripts\python.exe" (
  where py >nul 2>&1
  if not errorlevel 1 (
    py -3.12 -m venv ".venv" 2>nul
    if errorlevel 1 py -3 -m venv ".venv"
  ) else (
    where python >nul 2>&1
    if errorlevel 1 (
      echo No se encontro Python. Instale Python 3.12 x64 desde python.org.
      pause
      exit /b 1
    )
    python -m venv ".venv"
  )
)
if not exist ".venv\Scripts\python.exe" (
  echo No se pudo crear el entorno. Instale Python 3.12 x64 e intente nuevamente.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto fallo
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fallo
if not exist ".venv\Scripts\momwire-nec2c.exe" (
  echo Instalacion incompleta: falta momwire-nec2c.exe.
  goto fallo
)
".venv\Scripts\momwire-nec2c.exe" -version
if errorlevel 1 goto fallo
echo.
echo Instalacion correcta. Ya puede abrir Ejecutar_momwire.bat.
pause
exit /b 0
:fallo
echo.
echo Error de instalacion. Revise los mensajes anteriores.
pause
exit /b 1
