@echo off
setlocal EnableExtensions
cd /d "%~dp0"
set "PYTHONDONTWRITEBYTECODE=1"
set "VENV_PY=%~dp0.venv\Scripts\python.exe"
set "MOMWIRE_EXE=%~dp0.venv\Scripts\momwire-nec2c.exe"

echo ==============================================
echo INSTALADOR AUTOMATICO DE MOMWIRE PARA WINDOWS
echo ==============================================
echo.

echo [1/3] Buscando Python...
if exist "%VENV_PY%" goto existing_venv
call :find_python
if defined PYTHON_CMD goto found_python

echo       No se encontro Python 3.10 a 3.13 de 64 bits.
choice /C SN /N /M "Descargar e instalar Python 3.12.10 desde python.org? [S/N]: "
if errorlevel 2 goto canceled

call :install_python
if errorlevel 1 goto failure
set "PYTHON_FRESH=1"

:found_python
%PYTHON_CMD% -c "import sys,struct; print('      Encontrado: Python '+sys.version.split()[0]+' ('+str(struct.calcsize('P')*8)+' bits)'); print('      Ruta: '+sys.executable)"
if errorlevel 1 goto failure
if defined PYTHON_FRESH (
  echo       Instalado ahora; no se modificaron otras instalaciones de Python.
) else (
  echo       Se reutiliza; no se modifica su instalacion.
)
goto create_venv

:existing_venv
"%VENV_PY%" -c "import sys,struct; print('      Encontrado: Python '+sys.version.split()[0]+' ('+str(struct.calcsize('P')*8)+' bits)'); print('      Ruta: '+sys.executable)"
if errorlevel 1 goto failure
echo       Se reutiliza el Python del entorno .venv.
echo.
echo [2/3] Entorno .venv: existente.
goto install_momwire

:create_venv
echo.
echo [2/3] Entorno .venv: creando...
%PYTHON_CMD% -m venv "%~dp0.venv"
if errorlevel 1 goto failure
if not exist "%VENV_PY%" goto failure

:install_momwire
echo.
echo [3/3] momwire: instalando y verificando...
"%VENV_PY%" -m pip install --upgrade pip
if errorlevel 1 goto failure
"%VENV_PY%" -m pip install -r "%~dp0requirements.txt"
if errorlevel 1 goto failure
if not exist "%MOMWIRE_EXE%" (
  echo ERROR: no se instalo momwire-nec2c.exe.
  goto failure
)
"%VENV_PY%" -c "import importlib.metadata as m; print('Version momwire:', m.version('momwire'))"
if errorlevel 1 goto failure

echo.
echo Instalacion completada correctamente.
echo Ahora haga doble clic en Ejecutar_momwire.bat para simular una antena
pause
exit /b 0

:find_python
set "PYTHON_CMD="
where py >nul 2>&1
if errorlevel 1 goto check_local
py -3.12 -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
if not errorlevel 1 (
  set "PYTHON_CMD=py -3.12"
  goto :eof
)
py -3.13 -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
if not errorlevel 1 (
  set "PYTHON_CMD=py -3.13"
  goto :eof
)
py -3.11 -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
if not errorlevel 1 (
  set "PYTHON_CMD=py -3.11"
  goto :eof
)
py -3.10 -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
if not errorlevel 1 (
  set "PYTHON_CMD=py -3.10"
  goto :eof
)
:check_local
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
  "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" -c "import struct; assert struct.calcsize('P') == 8" >nul 2>&1
  if not errorlevel 1 (
    set "PYTHON_CMD="%LOCALAPPDATA%\Programs\Python\Python312\python.exe""
    goto :eof
  )
)
where python >nul 2>&1
if errorlevel 1 goto :eof
python -c "import sys,struct; assert (3,10) <= sys.version_info[:2] <= (3,13) and struct.calcsize('P') == 8" >nul 2>&1
if not errorlevel 1 set "PYTHON_CMD=python"
goto :eof

:install_python
set "PYSETUP=%TEMP%\python-3.12.10-amd64.exe"
echo Descargando Python 3.12.10 desde python.org...
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "$ErrorActionPreference='Stop'; $u='https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe'; $p=$env:PYSETUP; Invoke-WebRequest -Uri $u -OutFile $p; $s=Get-AuthenticodeSignature -FilePath $p; if($s.Status -ne 'Valid' -or $s.SignerCertificate.Subject -notmatch 'Python Software Foundation'){ throw 'El instalador no tiene una firma digital valida de Python Software Foundation.' }; Write-Host 'Firma digital de Python verificada.'"
if errorlevel 1 (
  echo ERROR: descarga o verificacion de firma fallida.
  exit /b 1
)
echo Instalando Python solo para el usuario actual...
start "" /wait "%PYSETUP%" /quiet InstallAllUsers=0 Include_launcher=1 InstallLauncherAllUsers=0 Include_pip=1 PrependPath=0 Include_test=0
if errorlevel 1 (
  echo ERROR: fallo el instalador oficial de Python.
  exit /b 1
)
set "PY312=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%PY312%" (
  echo ERROR: Python no aparece en la ruta de instalacion esperada.
  exit /b 1
)
"%PY312%" -c "import sys,struct; assert sys.version_info[:2] == (3,12) and struct.calcsize('P') == 8" >nul 2>&1
if errorlevel 1 (
  echo ERROR: la instalacion de Python no es valida.
  exit /b 1
)
set "PYTHON_CMD="%PY312%""
del /q "%PYSETUP%" >nul 2>&1
exit /b 0

:canceled
echo Instalacion cancelada. No se descargo Python.
pause
exit /b 1

:failure
echo.
echo ERROR: la instalacion no pudo completarse.
echo Revise los mensajes anteriores. No se ejecutara momwire.
pause
exit /b 1
