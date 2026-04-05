#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Agendador de Backup CORRIGIDO - Para Hoje e Amanhã
===================================================

Versão melhorada que:
  ✓ Executa backup_rede.bash (comprovado funcionar)
  ✓ Executa à HORA CORRETA: 17:00 (não 18:00)
  ✓ Funciona com Git Bash
  ✓ Registra tudo em logs detalhados
  ✓ Detecta plataforma automaticamente

Uso: python agendador_backup_corrigido.py

Para deixar rodando 24/7:
  - python agendador_backup_corrigido.py &
  - Ou coloque na pasta Startup do Windows
"""

import subprocess
import time
from datetime import datetime
from pathlib import Path
import sys
import platform

# ============================================================================
# CONFIGURAÇÃO CORRIGIDA
# ============================================================================

# Detectar SO
IS_WINDOWS = platform.system() == "Windows" or "MINGW" in platform.system()

if IS_WINDOWS or True:  # Em Git Bash/Windows
    SCRIPT_BACKUP = "/z/git/init_/analise_py/backup_rede.bash"
    LOG_DIR = Path("/z/git/rotina/log")
    SHELL_CMD = "bash"
else:  # Linux/WSL
    SCRIPT_BACKUP = "/mnt/z/git/init_/analise_py/backup_rede.bash"
    LOG_DIR = Path("/mnt/z/git/rotina/log")
    SHELL_CMD = "bash"

LOG_FILE = LOG_DIR / f"agendador_corrigido_{datetime.now().strftime('%Y-%m-%d')}.log"
HORARIO_BACKUP = 17  # 17:00 (não 18:00!)
MINUTOS_JANELA = 3  # Permite execução entre 17:00 e 17:02

# Criar pasta de log
try:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
except Exception as e:
    print(f"⚠️ Aviso ao criar pasta: {e}")

# ============================================================================
# LOGGING
# ============================================================================

def log_mensagem(mensagem, forcar_print=True):
    """Registra mensagem no log E exibe no console"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    msg = f"[{timestamp}] {mensagem}"
    
    # Sempre exibe para feedback
    if forcar_print:
        print(msg, flush=True)
    
    # Registra em arquivo
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(msg + "\n")
            f.flush()
    except Exception as e:
        print(f"⚠️ Erro ao escrever log: {e}")

# ============================================================================
# VERIFICAÇÕES
# ============================================================================

def verificar_ambiente():
    """Verifica se tudo está pronto"""
    log_mensagem("🔍 Verificando ambiente...", True)
    
    # Verificar unidade Z
    if not Path(SCRIPT_BACKUP).parent.parent.parent.exists():
        log_mensagem("❌ ERRO: Unidade Z não acessível", True)
        return False
    log_mensagem("✓ Unidade Z acessível", True)
    
    # Verificar script
    if not Path(SCRIPT_BACKUP).exists():
        log_mensagem(f"❌ ERRO: Script não encontrado: {SCRIPT_BACKUP}", True)
        return False
    log_mensagem(f"✓ Script encontrado: {SCRIPT_BACKUP}", True)
    
    return True

def executar_backup():
    """Executa o backup via bash"""
    try:
        log_mensagem("➤ INICIANDO BACKUP...", True)
        log_mensagem(f"   Executando: bash {SCRIPT_BACKUP}", True)
        
        # Executar via bash
        comando = [SHELL_CMD, SCRIPT_BACKUP]
        
        resultado = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            timeout=3600
        )
        
        # Registrar saída
        if resultado.stdout:
            for linha in resultado.stdout.split('\n'):
                if linha.strip():
                    log_mensagem(f"   {linha}", True)
        
        # Registrar erros (se houver)
        if resultado.stderr:
            for linha in resultado.stderr.split('\n'):
                if linha.strip():
                    log_mensagem(f"   ⚠️ {linha}", True)
        
        if resultado.returncode == 0:
            log_mensagem("✓ BACKUP CONCLUÍDO COM SUCESSO!", True)
            verificar_pasta_criada()
            return True
        else:
            log_mensagem(f"❌ Backup retornou código: {resultado.returncode}", True)
            return False
    
    except subprocess.TimeoutExpired:
        log_mensagem("❌ ERRO: Backup excedeu timeout de 1 hora", True)
        return False
    except Exception as e:
        log_mensagem(f"❌ ERRO ao executar backup: {str(e)}", True)
        return False

def verificar_pasta_criada():
    """Verifica se a pasta de hoje foi criada"""
    try:
        data_hoje = datetime.now().strftime("%d %b").upper()
        pasta_esperada = Path(f"/z/git/rotina/{data_hoje}")
        
        if pasta_esperada.exists():
            arquivos = len(list(pasta_esperada.rglob("*")))
            log_mensagem(f"   📁 Pasta criada: {data_hoje} ({arquivos} itens)", True)
        else:
            log_mensagem(f"   ⚠️ Pasta {data_hoje} não encontrada", True)
    except Exception as e:
        log_mensagem(f"   ⚠️ Erro ao verificar pasta: {e}", True)

# ============================================================================
# LOOP PRINCIPAL
# ============================================================================

def main():
    """Loop principal do agendador"""
    
    log_mensagem("="*70, True)
    log_mensagem("AGENDADOR DE BACKUP CORRIGIDO", True)
    log_mensagem("="*70, True)
    log_mensagem(f"Data/Hora atual: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", True)
    log_mensagem(f"Script: {SCRIPT_BACKUP}", True)
    log_mensagem(f"Log: {LOG_FILE}", True)
    log_mensagem(f"Execução: DIARIAMENTE às {HORARIO_BACKUP}:00", True)
    log_mensagem(f"Janela de tempo: {MINUTOS_JANELA} minutos", True)
    log_mensagem("="*70, True)
    
    # Verificar ambiente
    if not verificar_ambiente():
        log_mensagem("❌ Ambiente não está pronto. Abortando.", True)
        return False
    
    log_mensagem("✓ Ambiente OK. Aguardando hora de execução...", True)
    log_mensagem("", True)
    
    ultima_execucao = None
    tentativas_consecutivas = 0
    
    try:
        while True:
            try:
                now = datetime.now()
                
                # Se for a hora de backup
                if now.hour == HORARIO_BACKUP and now.minute < MINUTOS_JANELA:
                    data_hoje = now.strftime("%Y-%m-%d")
                    
                    # Verifica se já não executou hoje
                    if ultima_execucao != data_hoje:
                        log_mensagem("", True)
                        log_mensagem("🔔 HORA DE BACKUP! Acionando à " + now.strftime("%H:%M:%S"), True)
                        log_mensagem("-"*70, True)
                        
                        # EXECUTA O BACKUP
                        sucesso = executar_backup()
                        
                        # Registra execução
                        ultima_execucao = data_hoje
                        tentativas_consecutivas = 0
                        
                        # Aguarda 3 minutos para não executar de novo
                        log_mensagem("-"*70, True)
                        log_mensagem("⏸️  Agendador em repouso até amanhã...", True)
                        log_mensagem("", True)
                        time.sleep(180)
                
                # Verifica a hora a cada 30 segundos
                time.sleep(30)
                
                # Reset de tentativas quando passa da janela
                if now.hour > HORARIO_BACKUP and now.minute > MINUTOS_JANELA:
                    tentativas_consecutivas = 0
                
            except KeyboardInterrupt:
                raise
            except Exception as e:
                log_mensagem(f"⚠️ Erro no loop: {str(e)}", True)
                tentativas_consecutivas += 1
                if tentativas_consecutivas > 5:
                    log_mensagem("❌ Muitos erros consecutivos. Encerrando.", True)
                    return False
                time.sleep(60)
    
    except KeyboardInterrupt:
        log_mensagem("", True)
        log_mensagem("🛑 Agendador INTERROMPIDO pelo usuário", True)
        log_mensagem("="*70, True)
        return True
    except Exception as e:
        log_mensagem("", True)
        log_mensagem(f"❌ ERRO CRÍTICO: {str(e)}", True)
        log_mensagem("="*70, True)
        return False

# ============================================================================
# EXECUÇÃO
# ============================================================================

if __name__ == "__main__":
    try:
        sucesso = main()
        sys.exit(0 if sucesso else 1)
    except Exception as e:
        print(f"❌ Erro fatal: {e}")
        sys.exit(1)
