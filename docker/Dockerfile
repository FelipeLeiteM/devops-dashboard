# =============================================================
# Dockerfile - Dashboard de Infraestrutura DevOps
# Imagem baseada em Python 3.11 slim (menor tamanho)
# =============================================================

# Imagem base oficial do Python
FROM python:3.11-slim

# Metadados da imagem
LABEL maintainer="Grupo DevOps"
LABEL description="Dashboard de Infraestrutura - Projeto Integrador"
LABEL version="1.0.0"

# Variáveis de ambiente padrão
ENV APP_PORT=5000 \
    APP_DEBUG=false \
    LOG_LEVEL=INFO \
    APP_VERSION=1.0.0 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Diretório de trabalho dentro do container
WORKDIR /app

# Instala dependências do sistema operacional necessárias
RUN apt-get update && apt-get install -y \
    procps \
    curl \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Cria diretório de logs dentro do container
RUN mkdir -p /app/logs

# Copia o arquivo de dependências Python primeiro
# (camada separada = cache melhor no Docker)
COPY src/requirements.txt .

# Instala as dependências Python
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código-fonte da aplicação
COPY src/ .

# Cria usuário não-root por segurança (boa prática)
RUN adduser --disabled-password --gecos "" appuser && \
    chown -R appuser:appuser /app
USER appuser

# Expõe a porta da aplicação
EXPOSE 5000

# Health check automático do Docker
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Comando para iniciar a aplicação com Gunicorn (servidor de produção)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "60", "app:app"]
