#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Execução Imediata do Backup - PARA HOJE
==================================================

Usa este script para:
1. TESTAR AGORA o backup (cria pasta 21 JAN)
2. Verificar se tudo funciona
3. Depois ativar o agendador para amanhã

Uso:
  python executar_backup_agora.py

Resultado esperado:
  - Pasta /z/git/rotina/21 JAN criada
  - Arquivos copiados
  - Logs gerados
"""

import subprocess
import sys
from datetime import datetime
from pathlib import Path
import os

# Force UTF-8 output
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

SCRIPT_BACKUP = "/z/git/init_/analise_py/backup_rede.bash"
LOG_DIR = Path("/z/git/rotina/log")
DATA_HOJE = datetime.now().strftime("%d %b").upper()

# ============================================================================
# FUNCOES
# ============================================================================

def print_header(titulo):
    """Exibe header formatado"""
    print("")
    print("=" * 70)
    print(f"  {titulo}")
    print("=" * 70)
    print("")

def verificar_ambiente():
    """Verifica se ambiente está pronto"""
    print_header("[*] VERIFICACAO DE AMBIENTE")
    
    # Unidade Z
    if Path("/z").exists():
        print("[OK] Unidade Z acessivel")
    else:
        print("[ERRO] Unidade Z NAO encontrada!")
        return False
    
    # Script backup
    if Path(SCRIPT_BACKUP).exists():
        print(f"[OK] Script encontrado: {SCRIPT_BACKUP}")
    else:
        print(f"[ERRO] Script NAO encontrado: {SCRIPT_BACKUP}")
        return False
    
    # Pasta de log
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        print(f"✓ Pasta de log criada: {LOG_DIR}")
    except Exception as e:
        print(f"❌ ERRO ao criar pasta de log: {e}")
        return False
    
    return True

def executar_backup():
    """Executa o backup"""
    print_header("🚀 EXECUTANDO BACKUP AGORA")
    print(f"Data: {DATA_HOJE}")
    print(f"Hora: {datetime.now().strftime('%H:%M:%S')}")
    print("")
    
    try:
        comando = ["bash", SCRIPT_BACKUP]
        resultado = subprocess.run(
            comando,
            capture_output=False,
            text=True,
            timeout=3600
        )
        
        print("")
        return resultado.returncode == 0
    
    except subprocess.TimeoutExpired:
        print("❌ ERRO: Backup excedeu 1 hora")
        return False
    except Exception as e:
        print(f"❌ ERRO ao executar: {e}")
        return False

def verificar_resultado():
    """Verifica se a pasta foi criada"""
    print_header("✅ VERIFICANDO RESULTADO")
    
    pasta_esperada = Path(f"/z/git/rotina/{DATA_HOJE}")
    
    if pasta_esperada.exists():
        print(f"✓ Pasta criada: {pasta_esperada}")
        
        # Contar arquivos
        arquivos = list(pasta_esperada.rglob("*"))
        arquivos_ficheiros = [a for a in arquivos if a.is_file()]
        
        print(f"✓ Total de arquivos: {len(arquivos_ficheiros)}")
        
        # Listar alguns arquivos
        print("\nArquivos copiados:")
        for arquivo in arquivos_ficheiros[:10]:
            relativo = arquivo.relative_to(pasta_esperada)
            tamanho = arquivo.stat().st_size / (1024*1024)  # MB
            print(f"  - {relativo} ({tamanho:.2f} MB)")
        
        if len(arquivos_ficheiros) > 10:
            print(f"  ... e mais {len(arquivos_ficheiros) - 10} arquivos")
        
        return True
    else:
        print(f"❌ ERRO: Pasta NÃO foi criada: {pasta_esperada}")
        
        # Tentar listar o que existe
        parent = Path("/z/git/rotina")
        if parent.exists():
            print(f"\nPastas em {parent}:")
            for item in sorted(parent.iterdir()):
                if item.is_dir():
                    print(f"  - {item.name}")
        
        return False

def verificar_logs():
    """Verifica se logs foram gerados"""
    print_header("📋 LOGS GERADOS")
    
    # Log do scheduler
    log_scheduler = LOG_DIR / f"scheduler.log"
    if log_scheduler.exists():
        print(f"✓ Log do scheduler: {log_scheduler}")
    
    # Log do backup
    log_backup = LOG_DIR / f"backup_{datetime.now().strftime('%Y-%m-%d')}.log"
    if log_backup.exists():
        print(f"✓ Log do backup: {log_backup}")
        
        # Mostrar últimas linhas
        with open(log_backup, "r", encoding="utf-8") as f:
            linhas = f.readlines()
            print("\nÚltimas 5 linhas do log:")
            for linha in linhas[-5:]:
                print(f"  {linha.rstrip()}")

# ============================================================================
# MAIN
# ============================================================================

def main():
    """Execução principal"""
    
    print("")
    print("█" * 70)
    print("█  EXECUÇÃO IMEDIATA DO BACKUP - TESTE PARA HOJE (21 JAN)")
    print("█" * 70)
    
    # Verificar ambiente
    if not verificar_ambiente():
        print("")
        print("❌ Ambiente não pronto. Abortando.")
        return False
    
    input("Pressione ENTER para iniciar o backup agora...")
    
    # Executar backup
    if not executar_backup():
        print("")
        print("❌ Backup falhou!")
        return False
    
    # Verificar resultado
    sucesso = verificar_resultado()
    
    # Logs
    verificar_logs()
    
    # Resultado final
    print_header("📊 RESULTADO FINAL")
    if sucesso:
        print("✅ BACKUP EXECUTADO COM SUCESSO!")
        print("")
        print("Próximos passos:")
        print("1. Abra o folder: C:\\git\\rotina\\21 JAN\\")
        print("2. Verifique se os arquivos estão lá")
        print("3. Se tudo OK, use agendador_backup_corrigido.py para amanhã")
        print("")
        print("Para rodar amanhã automaticamente às 17:00:")
        print("  python agendador_backup_corrigido.py &")
    else:
        print("❌ BACKUP FALHOU - Verifique os logs acima")
    
    print("")
    print("█" * 70)
    print("")
    
    return sucesso

if __name__ == "__main__":
    try:
        sucesso = main()
        sys.exit(0 if sucesso else 1)
    except KeyboardInterrupt:
        print("\n\n🛑 Cancelado pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Erro fatal: {e}")
        sys.exit(1)
