#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Sincronização de Rede para Local
Copia arquivos da rede (/z/git) para diretório local
Executável diariamente para manter sincronização
"""

import shutil
import os
from datetime import datetime
from pathlib import Path
import logging
import sys

# Configuração de Logging
def configurar_logging(diretorio_log):
    """Configura sistema de logging com arquivo e console"""
    diretorio_log.mkdir(parents=True, exist_ok=True)
    
    arquivo_log = diretorio_log / f"sync_{datetime.now().strftime('%Y-%m-%d')}.log"
    
    # Formato do log
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        handlers=[
            logging.FileHandler(arquivo_log, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger(__name__)

def sincronizar_arquivos():
    """Sincroniza arquivos da rede para local"""
    
    # Caminhos
    REDE_ORIGEM = Path("z:\\git")
    LOCAL_DESTINO = Path("C:\\Users\\recep2\\Documents\\git\\sync_arquivos")
    LOG_DIR = Path("C:\\Users\\recep2\\Documents\\git\\logs")
    
    # Configurar logging
    logger = configurar_logging(LOG_DIR)
    
    logger.info("=" * 70)
    logger.info(f"SINCRONIZAÇÃO INICIADA - {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}")
    logger.info("=" * 70)
    
    try:
        # Verificar se origem existe
        if not REDE_ORIGEM.exists():
            logger.error(f"❌ ERRO: Caminho de rede não encontrado: {REDE_ORIGEM}")
            return False
        
        logger.info(f"✓ Rede detectada: {REDE_ORIGEM}")
        
        # Criar diretório de destino se não existir
        LOCAL_DESTINO.mkdir(parents=True, exist_ok=True)
        logger.info(f"✓ Diretório local pronto: {LOCAL_DESTINO}")
        
        # Diretórios/arquivos para sincronizar
        ITENS_PARA_SINCRONIZAR = [
            "init_",
            "analise_py",
            "rotina"
        ]
        
        arquivos_copiados = 0
        arquivos_erro = 0
        
        logger.info("\n📋 Iniciando cópia de arquivos...")
        
        for item in ITENS_PARA_SINCRONIZAR:
            origem_item = REDE_ORIGEM / item
            destino_item = LOCAL_DESTINO / item
            
            if not origem_item.exists():
                logger.warning(f"⚠ Item não encontrado na rede: {origem_item}")
                continue
            
            try:
                if origem_item.is_dir():
                    logger.info(f"\n📁 Sincronizando pasta: {item}")
                    
                    # Remove diretório destino se existir (para sincronização completa)
                    if destino_item.exists():
                        shutil.rmtree(destino_item)
                    
                    # Copia diretório inteiro
                    shutil.copytree(origem_item, destino_item)
                    logger.info(f"   ✓ Pasta '{item}' copiada com sucesso")
                    arquivos_copiados += 1
                    
                else:
                    logger.info(f"\n📄 Sincronizando arquivo: {item}")
                    shutil.copy2(origem_item, destino_item)
                    logger.info(f"   ✓ Arquivo '{item}' copiado com sucesso")
                    arquivos_copiados += 1
                    
            except Exception as e:
                logger.error(f"   ❌ Erro ao copiar '{item}': {str(e)}")
                arquivos_erro += 1
        
        # Resumo
        logger.info("\n" + "=" * 70)
        logger.info(f"📊 RESUMO DA SINCRONIZAÇÃO")
        logger.info(f"   • Itens copiados com sucesso: {arquivos_copiados}")
        logger.info(f"   • Erros encontrados: {arquivos_erro}")
        logger.info(f"   • Diretório de destino: {LOCAL_DESTINO}")
        logger.info("=" * 70)
        
        if arquivos_erro == 0:
            logger.info("✓ Sincronização concluída com SUCESSO!")
            return True
        else:
            logger.warning("⚠ Sincronização concluída com AVISOS!")
            return True
            
    except Exception as e:
        logger.error(f"❌ ERRO CRÍTICO: {str(e)}")
        return False

def main():
    """Função principal"""
    sucesso = sincronizar_arquivos()
    return 0 if sucesso else 1

if __name__ == "__main__":
    sys.exit(main())
