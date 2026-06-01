"""
Testes Automatizados - Dashboard de Infraestrutura
Testes unitários e de integração da API
"""

import pytest
import json
import sys
import os

# Adiciona o diretório src ao path para importar o app
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from app import app, get_cpu_metrics, get_memory_metrics, get_disk_metrics, get_uptime


# ============================================================
# CONFIGURAÇÃO DOS TESTES
# ============================================================

@pytest.fixture
def client():
    """Cria um cliente de teste para a API Flask"""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


# ============================================================
# TESTES UNITÁRIOS - Funções de coleta de métricas
# ============================================================

class TestCpuMetrics:
    """Testes unitários para métricas de CPU"""

    def test_cpu_metrics_returns_dict(self):
        result = get_cpu_metrics()
        assert isinstance(result, dict)

    def test_cpu_metrics_has_required_keys(self):
        result = get_cpu_metrics()
        assert "percent" in result
        assert "count_logical" in result
        assert "count_physical" in result

    def test_cpu_percent_is_valid(self):
        result = get_cpu_metrics()
        assert 0 <= result["percent"] <= 100

    def test_cpu_count_is_positive(self):
        result = get_cpu_metrics()
        assert result["count_logical"] > 0


class TestMemoryMetrics:
    """Testes unitários para métricas de memória"""

    def test_memory_metrics_returns_dict(self):
        result = get_memory_metrics()
        assert isinstance(result, dict)

    def test_memory_metrics_has_required_keys(self):
        result = get_memory_metrics()
        assert "total_gb" in result
        assert "used_gb" in result
        assert "percent" in result

    def test_memory_percent_is_valid(self):
        result = get_memory_metrics()
        assert 0 <= result["percent"] <= 100

    def test_memory_used_less_than_total(self):
        result = get_memory_metrics()
        assert result["used_gb"] <= result["total_gb"]


class TestDiskMetrics:
    """Testes unitários para métricas de disco"""

    def test_disk_metrics_returns_dict(self):
        result = get_disk_metrics()
        assert isinstance(result, dict)

    def test_disk_metrics_has_required_keys(self):
        result = get_disk_metrics()
        assert "total_gb" in result
        assert "used_gb" in result
        assert "free_gb" in result
        assert "percent" in result

    def test_disk_percent_is_valid(self):
        result = get_disk_metrics()
        assert 0 <= result["percent"] <= 100


class TestUptime:
    """Testes unitários para uptime do sistema"""

    def test_uptime_returns_dict(self):
        result = get_uptime()
        assert isinstance(result, dict)

    def test_uptime_has_required_keys(self):
        result = get_uptime()
        assert "boot_time" in result
        assert "uptime_formatted" in result
        assert "uptime_seconds" in result

    def test_uptime_seconds_is_positive(self):
        result = get_uptime()
        assert result["uptime_seconds"] > 0


# ============================================================
# TESTES DE INTEGRAÇÃO - Endpoints da API
# ============================================================

class TestHealthEndpoint:
    """Testes de integração para o endpoint /health"""

    def test_health_returns_200(self, client):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_returns_json(self, client):
        response = client.get("/health")
        data = json.loads(response.data)
        assert "status" in data
        assert data["status"] == "healthy"

    def test_health_has_timestamp(self, client):
        response = client.get("/health")
        data = json.loads(response.data)
        assert "timestamp" in data

    def test_health_has_version(self, client):
        response = client.get("/health")
        data = json.loads(response.data)
        assert "version" in data


class TestMetricsEndpoint:
    """Testes de integração para o endpoint /metrics"""

    def test_metrics_returns_200(self, client):
        response = client.get("/metrics")
        assert response.status_code == 200

    def test_metrics_has_all_sections(self, client):
        response = client.get("/metrics")
        data = json.loads(response.data)
        assert "cpu" in data
        assert "memory" in data
        assert "disk" in data
        assert "network" in data
        assert "uptime" in data

    def test_metrics_cpu_endpoint(self, client):
        response = client.get("/metrics/cpu")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "percent" in data

    def test_metrics_memory_endpoint(self, client):
        response = client.get("/metrics/memory")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "percent" in data

    def test_metrics_disk_endpoint(self, client):
        response = client.get("/metrics/disk")
        assert response.status_code == 200
        data = json.loads(response.data)
        assert "percent" in data


class TestProcessesEndpoint:
    """Testes de integração para o endpoint /processes"""

    def test_processes_returns_200(self, client):
        response = client.get("/processes")
        assert response.status_code == 200

    def test_processes_returns_list(self, client):
        response = client.get("/processes")
        data = json.loads(response.data)
        assert isinstance(data, list)

    def test_processes_max_10(self, client):
        response = client.get("/processes")
        data = json.loads(response.data)
        assert len(data) <= 10


class TestIndexEndpoint:
    """Testes para o endpoint raiz"""

    def test_index_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_index_has_endpoints_list(self, client):
        response = client.get("/")
        data = json.loads(response.data)
        assert "endpoints" in data
