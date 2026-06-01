"""
Dashboard de Infraestrutura - Aplicação Principal
Coleta métricas do sistema operacional Linux e expõe via API REST
"""

import os
import psutil
import subprocess
import logging
from datetime import datetime
from flask import Flask, jsonify, render_template_string
from flask_cors import CORS

# ============================================================
# CONFIGURAÇÃO DA APLICAÇÃO
# ============================================================
app = Flask(__name__)
CORS(app)

# Variáveis de ambiente (configuração separada do código)
PORT = int(os.getenv("APP_PORT", 5000))
DEBUG = os.getenv("APP_DEBUG", "false").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

# ============================================================
# CONFIGURAÇÃO DE LOGS
# ============================================================
log_dir = "/app/logs" if os.path.exists("/app") else "./logs"
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(f"{log_dir}/app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ============================================================
# FUNÇÕES DE COLETA DE MÉTRICAS DO SISTEMA
# ============================================================

def get_cpu_metrics():
    """Coleta métricas de CPU do sistema operacional"""
    return {
        "percent": psutil.cpu_percent(interval=1),
        "count_logical": psutil.cpu_count(logical=True),
        "count_physical": psutil.cpu_count(logical=False),
        "frequency_mhz": round(psutil.cpu_freq().current, 2) if psutil.cpu_freq() else 0
    }


def get_memory_metrics():
    """Coleta métricas de memória RAM"""
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "total_gb": round(mem.total / (1024 ** 3), 2),
        "used_gb": round(mem.used / (1024 ** 3), 2),
        "available_gb": round(mem.available / (1024 ** 3), 2),
        "percent": mem.percent,
        "swap_total_gb": round(swap.total / (1024 ** 3), 2),
        "swap_used_gb": round(swap.used / (1024 ** 3), 2),
        "swap_percent": swap.percent
    }


def get_disk_metrics():
    """Coleta métricas de armazenamento em disco"""
    disk = psutil.disk_usage("/")
    io = psutil.disk_io_counters()
    return {
        "total_gb": round(disk.total / (1024 ** 3), 2),
        "used_gb": round(disk.used / (1024 ** 3), 2),
        "free_gb": round(disk.free / (1024 ** 3), 2),
        "percent": disk.percent,
        "read_mb": round(io.read_bytes / (1024 ** 2), 2) if io else 0,
        "write_mb": round(io.write_bytes / (1024 ** 2), 2) if io else 0
    }


def get_network_metrics():
    """Coleta métricas de rede"""
    net = psutil.net_io_counters()
    return {
        "bytes_sent_mb": round(net.bytes_sent / (1024 ** 2), 2),
        "bytes_recv_mb": round(net.bytes_recv / (1024 ** 2), 2),
        "packets_sent": net.packets_sent,
        "packets_recv": net.packets_recv
    }


def get_processes():
    """Lista os 10 processos que mais consomem CPU"""
    processes = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "status"]):
        try:
            processes.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return sorted(processes, key=lambda x: x["cpu_percent"] or 0, reverse=True)[:10]


def get_uptime():
    """Retorna o uptime do sistema"""
    boot_time = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot_time
    hours, remainder = divmod(int(uptime.total_seconds()), 3600)
    minutes, seconds = divmod(remainder, 60)
    return {
        "boot_time": boot_time.strftime("%Y-%m-%d %H:%M:%S"),
        "uptime_formatted": f"{hours}h {minutes}m {seconds}s",
        "uptime_seconds": int(uptime.total_seconds())
    }


def get_docker_status():
    """Verifica status dos containers Docker (se disponível)"""
    try:
        result = subprocess.run(
            ["docker", "ps", "--format", "{{.Names}}\t{{.Status}}\t{{.Image}}"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            containers = []
            for line in result.stdout.strip().split("\n"):
                parts = line.split("\t")
                if len(parts) >= 3:
                    containers.append({
                        "name": parts[0],
                        "status": parts[1],
                        "image": parts[2]
                    })
            return {"available": True, "containers": containers}
        return {"available": True, "containers": []}
    except Exception:
        return {"available": False, "containers": []}


# ============================================================
# ROTAS DA API
# ============================================================

@app.route("/health")
def health():
    """Health check - verifica se a aplicação está funcionando"""
    logger.info("Health check solicitado")
    return jsonify({
        "status": "healthy",
        "version": APP_VERSION,
        "timestamp": datetime.now().isoformat()
    })


@app.route("/metrics")
def metrics():
    """Retorna todas as métricas do sistema"""
    logger.info("Métricas solicitadas")
    try:
        data = {
            "timestamp": datetime.now().isoformat(),
            "cpu": get_cpu_metrics(),
            "memory": get_memory_metrics(),
            "disk": get_disk_metrics(),
            "network": get_network_metrics(),
            "uptime": get_uptime(),
            "docker": get_docker_status()
        }
        return jsonify(data)
    except Exception as e:
        logger.error(f"Erro ao coletar métricas: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/metrics/cpu")
def metrics_cpu():
    return jsonify(get_cpu_metrics())


@app.route("/metrics/memory")
def metrics_memory():
    return jsonify(get_memory_metrics())


@app.route("/metrics/disk")
def metrics_disk():
    return jsonify(get_disk_metrics())


@app.route("/processes")
def processes():
    """Lista processos ativos ordenados por uso de CPU"""
    return jsonify(get_processes())


@app.route("/")
def index():
    """Redireciona para o dashboard"""
    return jsonify({
        "message": "Dashboard de Infraestrutura DevOps",
        "version": APP_VERSION,
        "endpoints": ["/health", "/metrics", "/metrics/cpu", "/metrics/memory", "/metrics/disk", "/processes"]
    })


# ============================================================
# INICIALIZAÇÃO
# ============================================================
if __name__ == "__main__":
    logger.info(f"Iniciando Dashboard de Infraestrutura v{APP_VERSION} na porta {PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=DEBUG)
