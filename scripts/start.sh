#!/bin/bash
# =============================================================
# start.sh - Script de Inicialização da Aplicação
# Gerencia start, stop, restart e status da aplicação
# =============================================================

APP_DIR="./src"
LOG_DIR="./logs"
PID_FILE="./app.pid"
APP_PORT=${APP_PORT:-5000}
LOG_FILE="$LOG_DIR/app.log"
TIMESTAMP=$(date "+%Y-%m-%d %H:%M:%S")

mkdir -p "$LOG_DIR"

log() { echo "[$TIMESTAMP] $1" | tee -a "$LOG_FILE"; }

# Verifica se a aplicação está rodando
is_running() {
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE")
        if kill -0 "$PID" 2>/dev/null; then
            return 0   # rodando
        fi
    fi
    return 1   # não está rodando
}

start() {
    log "=== INICIANDO APLICAÇÃO ==="
    if is_running; then
        log "⚠️  Aplicação já está rodando (PID: $(cat "$PID_FILE"))"
        return 1
    fi

    # Verifica se Python e dependências estão disponíveis
    if ! command -v python3 &>/dev/null; then
        log "❌ Python3 não encontrado!"
        exit 1
    fi

    # Instala dependências se necessário
    if [ -f "$APP_DIR/requirements.txt" ]; then
        log "Instalando dependências..."
        pip3 install -r "$APP_DIR/requirements.txt" -q
    fi

    # Configura variáveis de ambiente
    export APP_PORT="$APP_PORT"
    export APP_DEBUG="false"
    export LOG_LEVEL="INFO"

    # Inicia a aplicação em background
    cd "$APP_DIR" && python3 app.py >> "$LOG_FILE" 2>&1 &
    APP_PID=$!
    echo $APP_PID > "$PID_FILE"

    sleep 2

    if is_running; then
        log "✅ Aplicação iniciada com sucesso! PID: $APP_PID | Porta: $APP_PORT"
    else
        log "❌ Falha ao iniciar a aplicação. Verifique $LOG_FILE"
        rm -f "$PID_FILE"
        exit 1
    fi
}

stop() {
    log "=== PARANDO APLICAÇÃO ==="
    if ! is_running; then
        log "⚠️  Aplicação não está rodando"
        return 1
    fi
    PID=$(cat "$PID_FILE")
    kill "$PID" 2>/dev/null
    sleep 1
    rm -f "$PID_FILE"
    log "✅ Aplicação parada (PID: $PID)"
}

restart() {
    log "=== REINICIANDO APLICAÇÃO ==="
    stop
    sleep 1
    start
}

status() {
    echo "=== STATUS DA APLICAÇÃO ==="
    if is_running; then
        PID=$(cat "$PID_FILE")
        echo "✅ Status: RODANDO"
        echo "   PID: $PID"
        echo "   Porta: $APP_PORT"
        # Verifica health check
        HEALTH=$(curl -s "http://localhost:$APP_PORT/health" 2>/dev/null)
        if [ -n "$HEALTH" ]; then
            echo "   Health Check: OK"
        else
            echo "   Health Check: Sem resposta"
        fi
    else
        echo "❌ Status: PARADO"
    fi
}

# Executa o comando passado como argumento
case "$1" in
    start)   start ;;
    stop)    stop ;;
    restart) restart ;;
    status)  status ;;
    *)
        echo "Uso: $0 {start|stop|restart|status}"
        echo ""
        echo "  start   - Inicia a aplicação"
        echo "  stop    - Para a aplicação"
        echo "  restart - Reinicia a aplicação"
        echo "  status  - Exibe o status atual"
        exit 1
        ;;
esac
