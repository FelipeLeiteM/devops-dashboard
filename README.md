# 📊 Dashboard de Infraestrutura DevOps

> Projeto Integrador — DevOps e Sistemas Operacionais  
> Aplicação web de monitoramento de infraestrutura Linux com pipeline CI/CD completo

---

## 🎯 Objetivo do Projeto

Demonstrar na prática a integração entre **desenvolvimento de software**, **infraestrutura Linux** e **práticas DevOps modernas**, através de um Dashboard de monitoramento em tempo real que expõe métricas do sistema operacional via API REST.

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Uso no Projeto |
|---|---|
| **Python 3.11 + Flask** | API REST da aplicação |
| **psutil** | Coleta de métricas do sistema operacional |
| **Shell Script (Bash)** | Automação Linux (monitoramento, backup, start) |
| **Docker** | Containerização da aplicação |
| **Docker Compose** | Orquestração local |
| **Kubernetes** | Orquestração em produção |
| **GitHub Actions** | Pipeline CI/CD automatizado |
| **pytest** | Testes automatizados |
| **Git Flow** | Controle de versão |

---

## 📁 Estrutura do Projeto

```
devops-dashboard/
├── src/
│   ├── app.py              # Aplicação principal (API Flask)
│   └── requirements.txt    # Dependências Python
│
├── tests/
│   └── test_app.py         # Testes unitários e de integração
│
├── scripts/
│   ├── monitor.sh          # Monitoramento automático do sistema
│   ├── backup.sh           # Backup automatizado
│   └── start.sh            # Gerenciamento da aplicação (start/stop/status)
│
├── docker/
│   ├── Dockerfile          # Imagem Docker da aplicação
│   └── docker-compose.yml  # Orquestração com Docker Compose
│
├── k8s/
│   └── deployment.yml      # Manifests Kubernetes (Deployment + Service + HPA)
│
├── .github/
│   └── workflows/
│       └── ci-cd.yml       # Pipeline GitHub Actions
│
├── .env.example            # Exemplo de variáveis de ambiente
├── .gitignore              # Arquivos ignorados pelo Git
└── README.md               # Esta documentação
```

---

## 🚀 Como Executar o Projeto

### Pré-requisitos
- Python 3.11+
- Docker e Docker Compose
- Git

---

### Opção 1 — Rodar direto no Linux (sem Docker)

```bash
# 1. Clone o repositório
git clone https://github.com/seu-grupo/devops-dashboard.git
cd devops-dashboard

# 2. Instale as dependências Python
pip install -r src/requirements.txt

# 3. Configure as variáveis de ambiente
cp .env.example .env

# 4. Inicie a aplicação
bash scripts/start.sh start

# 5. Acesse a API
curl http://localhost:5000/health
curl http://localhost:5000/metrics
```

### Opção 2 — Rodar com Docker (recomendado)

```bash
# 1. Build e start com Docker Compose
cd docker
docker-compose up -d

# 2. Verifique os containers
docker ps

# 3. Acesse a aplicação
curl http://localhost:5000/health
```

---

## 🔌 Endpoints da API

| Endpoint | Descrição |
|---|---|
| `GET /health` | Health check — verifica se a aplicação está saudável |
| `GET /metrics` | Todas as métricas do sistema (CPU, RAM, Disco, Rede) |
| `GET /metrics/cpu` | Apenas métricas de CPU |
| `GET /metrics/memory` | Apenas métricas de memória RAM |
| `GET /metrics/disk` | Apenas métricas de disco |
| `GET /processes` | Top 10 processos por uso de CPU |

**Exemplo de resposta do `/metrics`:**
```json
{
  "timestamp": "2025-01-01T10:00:00",
  "cpu": { "percent": 23.5, "count_logical": 4 },
  "memory": { "total_gb": 8.0, "used_gb": 4.2, "percent": 52.5 },
  "disk": { "total_gb": 100.0, "used_gb": 45.3, "percent": 45.3 },
  "uptime": { "uptime_formatted": "2h 30m 15s" }
}
```

---

## 🐧 Sistemas Operacionais Linux

### Scripts de Automação

#### Monitoramento automático com cron
```bash
# Tornar scripts executáveis
chmod +x scripts/*.sh

# Executar monitoramento manualmente
bash scripts/monitor.sh

# Agendar monitoramento automático a cada 5 minutos (crontab)
crontab -e
# Adicione a linha:
# */5 * * * * /caminho/do/projeto/scripts/monitor.sh
```

#### Backup automatizado
```bash
# Executar backup manualmente
bash scripts/backup.sh

# Agendar backup diário às 2h da manhã
crontab -e
# Adicione a linha:
# 0 2 * * * /caminho/do/projeto/scripts/backup.sh
```

#### Gerenciar a aplicação
```bash
bash scripts/start.sh start    # Inicia
bash scripts/start.sh stop     # Para
bash scripts/start.sh restart  # Reinicia
bash scripts/start.sh status   # Verifica status
```

### Logs gerados
Os scripts geram logs em `./logs/`:
- `app.log` — logs da aplicação
- `monitor.log` — histórico do monitoramento
- `alertas.log` — alertas quando CPU/RAM/Disco excedem limites
- `backup.log` — histórico de backups

### Variáveis de Ambiente
```bash
export APP_PORT=5000        # Porta da aplicação
export APP_DEBUG=false      # Modo debug
export LOG_LEVEL=INFO       # Nível de log
```

---

## 🔄 Pipeline CI/CD (GitHub Actions)

O pipeline roda automaticamente em todo `push` ou `pull request` nas branches `main` e `develop`.

### Etapas do Pipeline

```
Push/PR
   │
   ▼
🧪 JOB 1: Testes
   ├─ Instala dependências
   ├─ Verifica sintaxe (flake8)
   └─ Executa pytest (unitários + integração)
   │
   ▼ (se testes passaram)
🐳 JOB 2: Build Docker
   ├─ Constrói a imagem Docker
   └─ Testa health check do container
   │
   ▼ (em paralelo)
☸️ JOB 3: Valida Kubernetes
   └─ Valida manifests com kubectl --dry-run
   │
   ▼
📋 JOB 4: Resultado
   └─ Exibe resumo do pipeline
```

---

## 🐳 Docker

### Build manual
```bash
# Build da imagem
docker build -f docker/Dockerfile -t devops-dashboard:latest .

# Rodar o container
docker run -d -p 5000:5000 --name meu-dashboard devops-dashboard:latest

# Ver logs do container
docker logs meu-dashboard

# Parar e remover
docker stop meu-dashboard && docker rm meu-dashboard
```

### Docker Compose
```bash
cd docker

docker-compose up -d      # Sobe em background
docker-compose ps         # Lista containers
docker-compose logs -f    # Acompanha logs
docker-compose down       # Para tudo
```

---

## ☸️ Kubernetes

### Deploy no cluster
```bash
# Aplicar todos os manifests
kubectl apply -f k8s/deployment.yml

# Verificar pods
kubectl get pods

# Verificar serviço
kubectl get services

# Ver logs de um pod
kubectl logs <nome-do-pod>

# Escalar manualmente
kubectl scale deployment devops-dashboard --replicas=3

# Remover tudo
kubectl delete -f k8s/deployment.yml
```

### O que está configurado no Kubernetes
- **Deployment** com 2 réplicas (alta disponibilidade)
- **RollingUpdate** — atualiza sem downtime
- **Liveness Probe** — reinicia container se travar
- **Readiness Probe** — só recebe tráfego quando estiver pronto
- **HorizontalPodAutoscaler** — escala de 2 a 5 pods conforme CPU
- **ConfigMap** — configurações separadas do código

---

## 🧪 Testes Automatizados

```bash
# Instalar dependências de teste
pip install -r src/requirements.txt

# Rodar todos os testes com detalhes
pytest tests/ -v

# Rodar com cobertura de código
pytest tests/ --cov=src --cov-report=term-missing
```

### O que está testado
- **Testes unitários**: `get_cpu_metrics()`, `get_memory_metrics()`, `get_disk_metrics()`, `get_uptime()`
- **Testes de integração**: todos os endpoints da API (`/health`, `/metrics`, `/processes`, etc.)

---

## 🌿 Git Flow — Organização das Branches

```
main          ← código estável, pronto para produção
  │
develop       ← integração de funcionalidades
  │
  ├── feature/monitoramento-cpu
  ├── feature/api-rest
  ├── feature/docker
  └── hotfix/correcao-logs
```

### Fluxo de trabalho
```bash
# 1. Criar branch de feature a partir de develop
git checkout develop
git checkout -b feature/minha-funcionalidade

# 2. Desenvolver, commitar
git add .
git commit -m "feat: adiciona endpoint de métricas de CPU"

# 3. Push e abrir Pull Request para develop
git push origin feature/minha-funcionalidade
# → Abrir PR no GitHub → Code Review → Merge

# 4. Quando develop estiver estável, merge para main
# → Abrir PR: develop → main → merge → pipeline CI/CD executa
```

---

## 📊 Monitoramento e Logs

```bash
# Acompanhar logs em tempo real
tail -f logs/app.log

# Ver apenas alertas
cat logs/alertas.log

# Ver logs do monitoramento
cat logs/monitor.log

# Ver logs do Docker
docker logs -f devops-dashboard

# Ver logs no Kubernetes
kubectl logs -f deployment/devops-dashboard
```

---

## ⚙️ Gerenciamento de Configuração

As configurações estão **separadas do código-fonte**:

| Arquivo | Conteúdo |
|---|---|
| `.env.example` | Template de variáveis (versionado) |
| `.env` | Valores reais (NÃO versionado — está no .gitignore) |
| `k8s/deployment.yml` → ConfigMap | Configurações do Kubernetes |
| `docker/docker-compose.yml` | Configurações do ambiente Docker |

**Regra:** código-fonte no Git, segredos e configs sensíveis nas variáveis de ambiente.

---

## 👥 Integrantes do Grupo

| Nome | Responsabilidade |
|---|---|
| Integrante 1 | API Flask + Testes |
| Integrante 2 | Scripts Linux + Monitoramento |
| Integrante 3 | Docker + Kubernetes |
| Integrante 4 | Pipeline CI/CD + Documentação |
