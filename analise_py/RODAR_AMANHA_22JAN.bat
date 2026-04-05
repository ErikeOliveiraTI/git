@echo off
REM ========================================================================
REM Script Simples para Rodar Backup Amanha (22 JAN) as 17:00
REM ========================================================================
REM Uso: clique 2x neste arquivo ANTES de 17:00 amanha
REM Resultado: criara pasta 22 JAN com arquivos as 17:00 em ponto
REM ========================================================================

echo.
echo ========================================================================
echo AGENDADOR DE BACKUP - PRONTO PARA AMANHA (22 JAN AS 17:00)
echo ========================================================================
echo.

cd /d z:\git\init_\analise_py

echo Verificando ambiente...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado!
    pause
    exit /b 1
)

echo [OK] Python encontrado
echo.

echo Iniciando agendador...
echo   Horario configurado: 17:00
echo   Script: backup_scheduler.py
echo   Deixe este terminal ABERTO
echo.

python backup_scheduler.py

pause
