@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
title Checklist ENEM 2027 (celular)

where python >nul 2>nul
if errorlevel 1 (
  echo Python nao encontrado no PATH. Instale o Python 3.10 ou superior e tente novamente.
  pause
  exit /b 1
)

call "%~dp0atualizar.bat"

python -X utf8 app.py --lan --open
if errorlevel 1 (
  echo.
  echo Nao foi possivel iniciar o modo celular. Veja as mensagens acima.
  pause
)
endlocal
