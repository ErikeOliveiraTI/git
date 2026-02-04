#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCRIPT DE BACKUP LOCAL
======================

Executa backup dos arquivos sincronizados localmente
Chamado pelo agendador automaticamente

Características:
✓ Backup rápido (arquivos já locais)
✓ Cria pastas por data
✓ Logs detalhados
✓ Sem dependência de rede
✓ Sem privilégios admin

USO:
    python executar_backup_local.py
"""

import shutil
import os
from datetime import datetime
from pathlib import Path
import logging
import sys

# ============================================================================
# CONFIGURAÇÃO
# ============================================================================

LOCAL_GIT = Path("C:\\Users\\recep2\\Documents\\git")
SYNC_DIR = LOCAL_GIT / "sync_arquivos"
BACKUP_DIR = LOCAL_GIT / "backups"
LOG_DIR = LOCAL_GIT / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================================
# LOGGING
# ============================================================================

def configurar_logging():
    """Configura sistema de logging"""
    arquivo_log = LOG_DIR / f"backup_local_{datetime.now().strftime('%Y-%m-%d')}.log"
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(arquivo_log, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ],
        force=True
    )
    
    return logging.getLogger(__name__)

logger = configurar_logging()

# ============================================================================
# FUNÇÕES
# ============================================================================

def executar_backup():
    """Executa backup dos arquivos locais"""
    
    logger.info("="*70)
    logger.info(f"BACKUP LOCAL INICIADO - {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")
    logger.info("="*70)
    
    try:
        # Verificar se pasta de sincronização existe
        if not SYNC_DIR.exists():
            logger.warning(f"⚠ Pasta de sincronização não encontrada: {SYNC_DIR}")
            logger.info("  → Execute sincronizador_rede.py primeiro")
            return False
        
        logger.info(f"✓ Pasta de sincronização encontrada: {SYNC_DIR}")
        
        # Criar diretório de backup com data
        data_hoje = datetime.now().strftime("%d %b").upper()  # Ex: "03 FEV"
        BACKUP_DESTINO = BACKUP_DIR / data_hoje
        
        # Se pasta de hoje já existe, remove para fazer backup limpo
        if BACKUP_DESTINO.exists():
            logger.info(f"  → Atualizando backup de hoje ({data_hoje})")
            shutil.rmtree(BACKUP_DESTINO)
        
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Diretório de backup pronto: {BACKUP_DIR}")
        
        logger.info(f"\n📋 Iniciando cópia para backup...")
        logger.info(f"  Origem:  {SYNC_DIR}")
        logger.info(f"  Destino: {BACKUP_DESTINO}")
        
        # Copiar arquivos sincronizados para backup
        shutil.copytree(SYNC_DIR, BACKUP_DESTINO)
        
        # Calcular tamanho
        tamanho_total = sum(
            os.path.getsize(os.path.join(r, f))
            for r, _, files in os.walk(BACKUP_DESTINO)
            for f in files
        ) / (1024 * 1024)  # Converter para MB
        
        logger.info(f"\n✓ Backup concluído com sucesso!")
        logger.info(f"  Data: {data_hoje}")
        logger.info(f"  Tamanho: {tamanho_total:.2f} MB")
        logger.info(f"  Local: {BACKUP_DESTINO}")
        
        # Resumo
        logger.info("\n" + "="*70)
        logger.info("📊 RESUMO DO BACKUP")
        logger.info(f"   • Data: {data_hoje}")
        logger.info(f"   • Tamanho: {tamanho_total:.2f} MB")
        logger.info(f"   • Localização: {BACKUP_DESTINO}")
        logger.info(f"   • Status: ✓ CONCLUÍDO COM SUCESSO")
        logger.info("="*70)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ ERRO ao fazer backup: {str(e)}")
        logger.error("="*70)
        return False

def main():
    """Função principal"""
    sucesso = executar_backup()
    sys.exit(0 if sucesso else 1)

if __name__ == "__main__":
    main()
