#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AGENDADOR DE BACKUP AUTOMÁTICO - SEM PRIVILÉGIO ADMIN
======================================================

Executa sincronização e backup automaticamente todos os dias
Funciona 100% em background sem interação

CARACTERÍSTICAS:
✓ Sem privilégios de administrador
✓ Roda silenciosamente 24/7
✓ Sincroniza rede → local
✓ Executa rotinas automaticamente
✓ Logs detalhados
✓ Pronto para produção

HORÁRIOS:
- 08:00 → Sincroniza arquivos da rede para local
- 18:00 → Executa backup dos arquivos locais

USO:
    python agendador_backup_local.py

PARA STARTUP AUTOMÁTICO:
    Coloque este script em:
    C:\Users\recep2\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\
"""

import subprocess
import time
from datetime import datetime, time as dtime
from pathlib import Path
import logging
import sys

# ============================================================================
# CONFIGURAÇÃO
# ============================================================================

# Diretórios
LOCAL_GIT = Path("C:\\Users\\recep2\\Documents\\git")
REDE_GIT = Path("z:\\git")
SYNC_DIR = LOCAL_GIT / "sync_arquivos"
LOG_DIR = LOCAL_GIT / "logs"
SCRIPT_SINCRO = LOCAL_GIT / "sincronizador_rede.py"
SCRIPT_BACKUP = LOCAL_GIT / "executar_backup_local.py"

# Horários de execução
HORARIO_SINCRO = dtime(8, 0)    # 08:00 - Sincroniza da rede
HORARIO_BACKUP = dtime(18, 0)   # 18:00 - Executa backup

# Criar pasta de logs
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Configurar logging
log_file = LOG_DIR / f"agendador_{datetime.now().strftime('%Y-%m-%d')}.log"
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# FUNÇÕES
# ============================================================================

def registrar(mensagem, nivel="INFO"):
    """Registra mensagem no log"""
    if nivel == "INFO":
        logger.info(mensagem)
    elif nivel == "ERROR":
        logger.error(mensagem)
    elif nivel == "WARNING":
        logger.warning(mensagem)

def executar_comando(comando, descricao):
    """Executa comando Python e registra resultado"""
    try:
        registrar(f"Iniciando: {descricao}...")
        resultado = subprocess.run(
            [sys.executable, str(comando)],
            capture_output=True,
            text=True,
            timeout=3600
        )
        
        if resultado.returncode == 0:
            registrar(f"✓ {descricao} concluído com sucesso")
            return True
        else:
            registrar(f"✗ {descricao} falhou: {resultado.stderr}", "ERROR")
            return False
            
    except subprocess.TimeoutExpired:
        registrar(f"✗ {descricao} expirou (timeout > 1 hora)", "ERROR")
        return False
    except Exception as e:
        registrar(f"✗ Erro ao executar {descricao}: {str(e)}", "ERROR")
        return False

def sincronizar_rede():
    """Sincroniza arquivos da rede para local (08:00)"""
    if SCRIPT_SINCRO.exists():
        registrar("\n" + "="*70)
        registrar("🔄 SINCRONIZAÇÃO DA REDE")
        registrar("="*70)
        
        sucesso = executar_comando(SCRIPT_SINCRO, "Sincronização de rede")
        
        registrar("="*70 + "\n")
        return sucesso
    else:
        registrar(f"⚠ Script de sincronização não encontrado: {SCRIPT_SINCRO}", "WARNING")
        return False

def executar_backup():
    """Executa backup dos arquivos locais (18:00)"""
    if SCRIPT_BACKUP.exists():
        registrar("\n" + "="*70)
        registrar("💾 BACKUP LOCAL")
        registrar("="*70)
        
        sucesso = executar_comando(SCRIPT_BACKUP, "Backup local")
        
        registrar("="*70 + "\n")
        return sucesso
    else:
        registrar(f"⚠ Script de backup não encontrado: {SCRIPT_BACKUP}", "WARNING")
        return False

def loop_agendador():
    """Loop principal - monitora hora e executa tarefas"""
    
    registrar("="*70)
    registrar("🚀 AGENDADOR INICIADO")
    registrar("="*70)
    registrar(f"Horário sincronização: {HORARIO_SINCRO.strftime('%H:%M')}")
    registrar(f"Horário backup:        {HORARIO_BACKUP.strftime('%H:%M')}")
    registrar(f"Diretório local:       {LOCAL_GIT}")
    registrar(f"Diretório rede:        {REDE_GIT}")
    registrar(f"Pasta sincronização:   {SYNC_DIR}")
    registrar(f"Pasta logs:            {LOG_DIR}")
    registrar("="*70)
    registrar("Pressione Ctrl+C para interromper\n")
    
    ultima_sincro = None
    ultimo_backup = None
    
    try:
        while True:
            agora = datetime.now()
            hora_atual = agora.time()
            
            # Verificar sincronização (08:00)
            if (hora_atual >= HORARIO_SINCRO and 
                (ultima_sincro is None or ultima_sincro.date() < agora.date())):
                
                sincronizar_rede()
                ultima_sincro = agora
                registrar(f"⏰ Próxima sincronização: {agora.strftime('%d-%m-%Y')} às {HORARIO_SINCRO.strftime('%H:%M')}\n")
            
            # Verificar backup (18:00)
            if (hora_atual >= HORARIO_BACKUP and 
                (ultimo_backup is None or ultimo_backup.date() < agora.date())):
                
                executar_backup()
                ultimo_backup = agora
                registrar(f"⏰ Próximo backup: {agora.strftime('%d-%m-%Y')} às {HORARIO_BACKUP.strftime('%H:%M')}\n")
            
            # Verificar a cada 60 segundos
            time.sleep(60)
            
    except KeyboardInterrupt:
        registrar("\n" + "="*70)
        registrar("⏹️  AGENDADOR INTERROMPIDO")
        registrar("="*70)

def main():
    """Função principal"""
    try:
        loop_agendador()
    except Exception as e:
        registrar(f"❌ ERRO CRÍTICO: {str(e)}", "ERROR")
        sys.exit(1)

if __name__ == "__main__":
    main()
