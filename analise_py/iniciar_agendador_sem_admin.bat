@echo off
REM Script para iniciar o agendador de backup SEM ADMIN - BACKGROUND SILENCIOSO
REM Coloque na pasta Startup do Windows
REM NÃO exibe console, roda completamente em background

REM Executa Python de forma invisível usando VBScript
set "PYTHON_SCRIPT=z:\git\init_\analise_py\agendador_sem_admin.py"

REM Cria arquivo VBScript temporário para rodar sem janela visível
set "TEMP_VBS=%TEMP%\backup_runner_%RANDOM%.vbs"

(
    echo Set objShell = CreateObject("WScript.Shell"^)
    echo strCommand = "python.exe """ & PYTHON_SCRIPT & """"
    echo objShell.Run strCommand, 0, False
) > "%TEMP_VBS%"

REM Executa o VBScript
cscript.exe "%TEMP_VBS%"

REM Limpa o arquivo temporário
del /Q "%TEMP_VBS%"

exit /b 0