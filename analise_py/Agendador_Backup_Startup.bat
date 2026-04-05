@echo off
REM ========================================================================
REM AGENDADOR DE BACKUP - EXECUTA NO LOGIN DO WINDOWS
REM ========================================================================
REM Este arquivo deve ser copiado para:
REM C:\Users\recep2\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup
REM
REM Resultado: Scheduler roda automaticamente quando faz login
REM ========================================================================

echo ========================================================================
echo AGENDADOR DE BACKUP - INICIANDO NO LOGIN
echo ========================================================================
echo.

cd /d z:\git\init_\analise_py

REM Verificar se Python existe
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado!
    timeout /t 5 >nul
    exit /b 1
)

echo [OK] Python encontrado
echo [INFO] Iniciando scheduler...
echo [INFO] Deixe este terminal ABERTO para monitorar
echo.

REM Executar scheduler em background (sem bloquear outras tarefas)
start /min python backup_scheduler.py

REM Aguardar um pouco para confirmar inicializacao
timeout /t 2 >nul

echo [OK] Scheduler iniciado com sucesso!
echo [INFO] Monitore os logs em: /z/git/rotina/log/scheduler.log
echo.
echo Janela sera minimizada. Pode fechar este terminal.
echo.

exit /b 0
