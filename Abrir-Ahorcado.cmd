@echo off
setlocal
title Juego del Ahorcado - Paso 2
pushd "%~dp0" || goto archivos
set "programa=interfaz.py"
if /i "%~1"=="--consola" set "programa=main.py"
if not exist "%programa%" goto sin_programa

py.exe -3 --version >nul 2>&1
if not errorlevel 1 goto con_py
python.exe --version >nul 2>&1
if errorlevel 1 goto sin_python

python.exe -B "%programa%"
goto terminar

:con_py
py.exe -3 -B "%programa%"
goto terminar

:sin_programa
echo No se encontro %programa% junto a este archivo.
goto error

:sin_python
echo No se encontro Python 3. Instala Python 3 para abrir el juego.
goto error

:archivos
echo No se pudo abrir la carpeta del juego.
pause
exit /b 1

:error
popd
pause
exit /b 1

:terminar
set "resultado=%errorlevel%"
popd
if not "%resultado%"=="0" echo El programa termino con un error. Revisa el mensaje anterior.
pause
exit /b %resultado%
