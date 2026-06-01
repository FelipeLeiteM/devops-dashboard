#!/bin/bash
# =============================================================
# backup.sh - Script de Backup Automatizado
# Realiza backup da aplicação com logs e organização
# =============================================================

BACKUP_DIR="./backups"
SOURCE_DIR="./src"
LOG_DIR="./logs"
LOG_FILE="$LOG_DIR/backup.log"
TIMESTAMP=$(date "+%Y%m%d_%H%M%S")
DATA_LEGIVEL=$(date "+%Y-%m-%d %H:%M:%S")
BACKUP_NOME="backup_${TIMESTAMP}.tar.gz"
BACKUP_PATH="${BACKUP_DIR}/${BACKUP_NOME}"
MANTER_BACKUPS=7   # Quantos backups manter

mkdir -p "$BACKUP_DIR" "$LOG_DIR"

# =============================================================
log() { echo "[$DATA_LEGIVEL] $1" | tee -a "$LOG_FILE"; }

log "=== INICIANDO BACKUP ==="
log "Origem: $SOURCE_DIR"
log "Destino: $BACKUP_PATH"

# Verifica se a origem existe
if [ ! -d "$SOURCE_DIR" ]; then
    log "ERRO: Diretório de origem '$SOURCE_DIR' não encontrado!"
    exit 1
fi

# Realiza o backup comprimido
tar -czf "$BACKUP_PATH" "$SOURCE_DIR" 2>/dev/null
STATUS=$?

if [ $STATUS -eq 0 ]; then
    TAMANHO=$(du -sh "$BACKUP_PATH" | cut -f1)
    log "✅ Backup concluído com sucesso!"
    log "Arquivo: $BACKUP_NOME | Tamanho: $TAMANHO"
else
    log "❌ ERRO ao criar backup (código: $STATUS)"
    exit 1
fi

# Remove backups antigos (mantém apenas os últimos N)
log "Verificando backups antigos (manter: $MANTER_BACKUPS)..."
TOTAL=$(ls -1 "$BACKUP_DIR"/backup_*.tar.gz 2>/dev/null | wc -l)
if [ "$TOTAL" -gt "$MANTER_BACKUPS" ]; then
    REMOVER=$((TOTAL - MANTER_BACKUPS))
    ls -1t "$BACKUP_DIR"/backup_*.tar.gz | tail -n "$REMOVER" | while read -r arquivo; do
        rm "$arquivo"
        log "🗑️  Removido backup antigo: $(basename "$arquivo")"
    done
fi

TOTAL_FINAL=$(ls -1 "$BACKUP_DIR"/backup_*.tar.gz 2>/dev/null | wc -l)
log "Total de backups armazenados: $TOTAL_FINAL"
log "=== BACKUP FINALIZADO ==="
