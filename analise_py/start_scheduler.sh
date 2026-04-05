#!/bin/bash
# Wrapper para iniciar o scheduler em background

cd /z/git/init_/analise_py

# Remover arquivo antigo
rm -f /z/git/rotina/log/scheduler.log

# Iniciar em background
python backup_scheduler.py &

exit 0
