@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

where git >nul 2>nul
if errorlevel 1 (
  echo [atualizar] Git nao encontrado; pulando a verificacao de atualizacoes.
  goto :eof
)
if not exist ".git" (
  echo [atualizar] Esta pasta nao e um clone Git; para receber atualizacoes automaticas, clone o repositorio.
  goto :eof
)

set "GIT_TERMINAL_PROMPT=0"
set "GIT_ASKPASS="
set "GIT_SSH_COMMAND=ssh -o BatchMode=yes"

git rev-parse --is-inside-work-tree >nul 2>nul
if errorlevel 1 (
  echo [atualizar] Repositorio Git invalido; pulando a verificacao de atualizacoes.
  goto :eof
)

set "BEFORE="
set "AFTER="
for /f "usebackq delims=" %%i in (`git rev-parse HEAD 2^>nul`) do set "BEFORE=%%i"
if not defined BEFORE goto :falhou

echo [atualizar] Verificando atualizacoes no GitHub...
git -c http.lowSpeedLimit=1 -c http.lowSpeedTime=10 pull --ff-only --quiet >nul 2>nul
if errorlevel 1 goto :falhou

for /f "usebackq delims=" %%i in (`git rev-parse HEAD 2^>nul`) do set "AFTER=%%i"
if /i "%BEFORE%"=="%AFTER%" (
  echo [atualizar] Voce ja esta na versao mais recente.
  goto :eof
)

echo [atualizar] Projeto atualizado para a versao mais recente:
git --no-pager log --oneline "%BEFORE%..%AFTER%"

git diff --name-only "%BEFORE%" "%AFTER%" -- requirements.txt | findstr /r "." >nul
if not errorlevel 1 (
  where python >nul 2>nul
  if errorlevel 1 (
    echo [atualizar] Aviso: requirements.txt mudou, mas o Python nao foi encontrado no PATH.
  ) else (
    echo [atualizar] Dependencias mudaram; instalando com pip...
    python -X utf8 -m pip install -r requirements.txt --quiet --disable-pip-version-check
    if errorlevel 1 echo [atualizar] Aviso: falha ao instalar as dependencias. Rode manualmente: python -m pip install -r requirements.txt
  )
)
goto :eof

:falhou
echo [atualizar] Nao foi possivel atualizar agora ^(sem internet ou alteracoes locais conflitantes^). Continuando com a versao atual.
goto :eof
