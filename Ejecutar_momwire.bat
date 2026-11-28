@echo off
setlocal
cd /d "%~dp0"
set PYTHONDONTWRITEBYTECODE=1
set "PYTHON=%~dp0.venv\Scripts\python.exe"
set "ENGINE=%~dp0.venv\Scripts\momwire-nec2c.exe"

if not exist "%PYTHON%" (
  echo momwire no esta instalado en esta carpeta.
  echo Ejecute primero Instalar_momwire.bat.
  pause
  exit /b 1
)
if not exist "%ENGINE%" (
  echo No se encontro momwire-nec2c.exe en el entorno Python.
  echo Ejecute primero Instalar_momwire.bat.
  pause
  exit /b 1
)

"%PYTHON%" -B "%~dp0seleccionar_y_ejecutar.py" "%ENGINE%"
set "RESULTADO=%ERRORLEVEL%"
if not "%RESULTADO%"=="0" echo La ejecucion termino con un problema. Revise los mensajes.
pause
exit /b %RESULTADO%
