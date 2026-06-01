#!/bin/bash
# =============================================================
# monitor.sh - Script de Monitoramento do Sistema Linux
# Coleta métricas e registra em log automaticamente
# =============================================================

# Diretório de logs (cria se não existir)
LOG_DIR="./logs"
mkdir -p "$LOG_DIR"

LOG_FILE="$LOG_DIR/monitor.log"
ALERT_FILE="$LOG_DIR/alertas.log"

# Limites de alerta (em %)
CPU_LIMITE=80
MEM_LIMITE=85
DISCO_LIMITE=90

# Timestamp atual
TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")

# =============================================================
# FUNÇÕES
# =============================================================

log() {
    echo "[$TIMESTAMP] $1" | tee -a "$LOG_FILE"
}

alerta() {
    echo "[$TIMESTAMP] ⚠️  ALERTA: $1" | tee -a "$ALERT_FILE" "$LOG_FILE"
}

separador() {
    echo "----------------------------------------" >> "$LOG_FILE"
}

# =============================================================
# COLETA DE MÉTRICAS
# =============================================================

log "=== INÍCIO DO MONITORAMENTO ==="
separador

# --- CPU ---
CPU_USO=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | cut -d'.' -f1)
log "CPU: ${CPU_USO}% em uso"

if [ "$CPU_USO" -ge "$CPU_LIMITE" ] 2>/dev/null; then
    alerta "CPU em ${CPU_USO}% - acima do limite de ${CPU_LIMITE}%"
fi

# --- Memória RAM ---
MEM_INFO=$(free -m | awk 'NR==2{printf "Total: %sMB | Usado: %sMB | Livre: %sMB | Uso: %.1f%%", $2, $3, $4, $3*100/$2}')
MEM_PERCENT=$(free | awk 'NR==2{printf "%.0f", $3*100/$2}')
log "Memória - $MEM_INFO"

if [ "$MEM_PERCENT" -ge "$MEM_LIMITE" ] 2>/dev/null; then
    alerta "Memória em ${MEM_PERCENT}% - acima do limite de ${MEM_LIMITE}%"
fi

# --- Disco ---
DISCO_INFO=$(df -h / | awk 'NR==2{print "Total: "$2" | Usado: "$3" | Livre: "$4" | Uso: "$5}')
DISCO_PERCENT=$(df / | awk 'NR==2{print $5}' | tr -d '%')
log "Disco - $DISCO_INFO"

if [ "$DISCO_PERCENT" -ge "$DISCO_LIMITE" ] 2>/dev/null; then
    alerta "Disco em ${DISCO_PERCENT}% - acima do limite de ${DISCO_LIMITE}%"
fi

# --- Uptime ---
UPTIME=$(uptime -p)
log "Uptime: $UPTIME"

# --- Processos ativos ---
NUM_PROCESSOS=$(ps aux | wc -l)
log "Processos ativos: $NUM_PROCESSOS"

# --- Top 5 processos por CPU ---
log "Top 5 processos (CPU):"
ps aux --sort=-%cpu | awk 'NR>=2 && NR<=6 {printf "  PID: %-8s CPU: %-6s MEM: %-6s CMD: %s\n", $2, $3, $4, $11}' >> "$LOG_FILE"

# --- Status da aplicação (se estiver rodando) ---
APP_PID=$(pgrep -f "python.*app.py" || pgrep -f "gunicorn")
if [ -n "$APP_PID" ]; then
    log "Aplicação rodando - PID: $APP_PID"
else
    log "Aplicação NÃO está rodando"
fi

# --- Status Docker (se disponível) ---
if command -v docker &>/dev/null; then
    CONTAINERS=$(docker ps --format "{{.Names}}: {{.Status}}" 2>/dev/null)
    if [ -n "$CONTAINERS" ]; then
        log "Containers Docker:"
        echo "$CONTAINERS" | while read -r linha; do
            log "  → $linha"
        done
    else
        log "Nenhum container Docker em execução"
    fi
fi

separador
log "=== FIM DO MONITORAMENTO ==="
echo ""

# Rotação de logs (mantém apenas os últimos 1000 registros)
if [ -f "$LOG_FILE" ]; then
    tail -n 1000 "$LOG_FILE" > "${LOG_FILE}.tmp" && mv "${LOG_FILE}.tmp" "$LOG_FILE"
fi

echo "✅ Monitoramento registrado em: $LOG_FILE"
