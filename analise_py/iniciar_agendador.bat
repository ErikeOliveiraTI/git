@echo off
REM Script para iniciar o agendador de backup automaticamente
REM Executa em background sem pausar

cd /z/git/init_/analise_py
start "" python backup_scheduler.py

exit /b
