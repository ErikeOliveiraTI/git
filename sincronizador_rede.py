#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SINCRONIZADOR DE REDE PARA LOCAL
================================

Copia arquivos da rede (z:\git) para diretório local
Utilizado pelo agendador para garantir disponibilidade local

CARACTERÍSTICAS:
✓ Sincroniza arquivos da rede
✓ Tratamento de erros robusto
✓ Logs detalhados
✓ Sem privilégios admin
✓ Multiplataforma

USO:
    python sincronizador_rede.py --once      # Uma única vez
    python sincronizador_rede.py --watch     # Monitorar continuamente
"""

import shutil
import os
from datetime import datetime
from pathlib import Path
import logging
import sys
import time

# ============================================================================
# CONFIGURAÇÃO
# ============================================================================

REDE_ORIGEM = Path("z:\\git")
LOCAL_DESTINO = Path("C:\\Users\\recep2\\Documents\\git\\sync_arquivos")
LOG_DIR = Path("C:\\Users\\recep2\\Documents\\git\\logs")

# Diretórios/arquivos para sincronizar
ITENS_SINCRONIZAR = [
    "init_",
    "analise_py",
    "rotina"
]

# ============================================================================
# LOGGING
# ============================================================================

def configurar_logging():
    """Configura sistema de logging"""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    
    arquivo_log = LOG_DIR / f"sincronizador_{datetime.now().strftime('%Y-%m-%d')}.log"
    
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

def sincronizar_uma_vez():
    """Sincroniza arquivos uma única vez"""
    
    logger.info("="*70)
    logger.info(f"SINCRONIZAÇÃO INICIADA - {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")
    logger.info("="*70)
    
    try:
        # Verificar se origem existe
        if not REDE_ORIGEM.exists():
            logger.error(f"❌ ERRO: Rede não acessível: {REDE_ORIGEM}")
            return False
        
        logger.info(f"✓ Rede detectada: {REDE_ORIGEM}")
        
        # Criar diretório local
        LOCAL_DESTINO.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Diretório local pronto: {LOCAL_DESTINO}")
        
        arquivos_copiados = 0
        arquivos_erro = 0
        
        logger.info("\n📋 Iniciando sincronização...")
        
        for item in ITENS_SINCRONIZAR:
            origem_item = REDE_ORIGEM / item
            destino_item = LOCAL_DESTINO / item
            
            if not origem_item.exists():
                logger.warning(f"⚠ Item não encontrado: {origem_item}")
                continue
            
            try:
                if origem_item.is_dir():
                    logger.info(f"\n📁 Sincronizando: {item}")
                    
                    # Remove destino se existir (sincronização completa)
                    if destino_item.exists():
                        shutil.rmtree(destino_item)
                    
                    # Copia diretório
                    shutil.copytree(origem_item, destino_item)
                    logger.info(f"   ✓ Pasta sincronizada")
                    arquivos_copiados += 1
                    
                else:
                    logger.info(f"\n📄 Sincronizando: {item}")
                    shutil.copy2(origem_item, destino_item)
                    logger.info(f"   ✓ Arquivo sincronizado")
                    arquivos_copiados += 1
                    
            except Exception as e:
                logger.error(f"   ❌ Erro: {str(e)}")
                arquivos_erro += 1
        
        # Resumo
        logger.info("\n" + "="*70)
        logger.info(f"📊 RESUMO")
        logger.info(f"   • Itens sincronizados: {arquivos_copiados}")
        logger.info(f"   • Erros: {arquivos_erro}")
        logger.info(f"   • Destino: {LOCAL_DESTINO}")
        logger.info("="*70)
        
        return arquivos_erro == 0
        
    except Exception as e:
        logger.error(f"❌ ERRO CRÍTICO: {str(e)}")
        return False
def main():
    """Função principal"""
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "--once":
            # Uma única sincronização
            sucesso = sincronizar_uma_vez()
            sys.exit(0 if sucesso else 1)
        elif sys.argv[1] == "--watch":
            # Sincronizar a cada 60 minutos continuamente
            logger.info("Modo watch: sincroniza no máximo 1 vez por dia (verifica a cada 60 minutos)")
            # Arquivo marcador para evitar múltiplas execuções no mesmo dia
            marcador = LOG_DIR / "last_run.txt"

            def ler_ultima_data():
                try:
                    if marcador.exists():
                        return marcador.read_text(encoding='utf-8').strip()
                except Exception:
                    return None
                return None

            def gravar_ultima_data(data_str: str):
                try:
                    marcador.write_text(data_str, encoding='utf-8')
                except Exception as e:
                    logger.warning(f"Não foi possível gravar marcador de execução: {e}")

            while True:
                hoje = datetime.now().date().isoformat()
                ultima = ler_ultima_data()
                if ultima != hoje:
                    logger.info(f"Nenhuma execução registrada para hoje ({hoje}). Iniciando sincronização.")
                    ok = sincronizar_uma_vez()
                    if ok:
                        gravar_ultima_data(hoje)
                    else:
                        logger.warning("Sincronização falhou — tentará novamente na próxima verificação.")
                else:
                    logger.info(f"Sincronização já executada hoje ({hoje}). Pulando.")

                # Aguarda 60 minutos antes de checar novamente
                time.sleep(3600)
        else:
            print("Uso:")
            print("  python sincronizador_rede.py --once   # Uma vez")
            print("  python sincronizador_rede.py --watch  # A cada 60 min")
            sys.exit(1)
    else:
        # Padrão: sincronizar uma vez
        sucesso = sincronizar_uma_vez()
        sys.exit(0 if sucesso else 1)

if __name__ == "__main__":
    main()
