@echo off
REM ========================================================================
REM INICIAR AGENDADOR DE BACKUP AUTOMATICAMENTE
REM ========================================================================
REM
REM Este arquivo inicia o agendador de backup que:
REM  • Sincroniza rede → local às 08:00
REM  • Executa backup local às 18:00
REM  • Roda 24/7 silenciosamente
REM
REM Localização: C:\Users\recep2\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\
REM
REM ========================================================================

REM Evitar janela preta visível
if "%1"=="" (
    start /min "%~0" %0
    exit /b
)

REM Inicia agendador Python
python "C:\Users\recep2\Documents\git\agendador_backup_local.py"

REM Se Python não encontrado, tente com python.exe
if errorlevel 1 (
    python.exe "C:\Users\recep2\Documents\git\agendador_backup_local.py"
)
