FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    gcc \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# CRÍTICO: Copiar requirements ANTES
COPY requirements.txt .

# Instalar dependencias Python
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Verificar instalación (debug)
RUN echo "=== Paquetes instalados ===" && pip list

# Copiar código fuente
COPY . .

# Script simplificado y funcional
RUN printf '#!/bin/bash\n\
    set -e\n\
    echo "🐍 Python: $(python --version)"\n\
    echo "📦 Verificando dependencias..."\n\
    python -c "import kafka, pymongo; print(\"✅ Dependencias OK\")" || exit 1\n\
    \n\
    echo "🔍 Esperando Kafka..."\n\
    until nc -z kafka 9092; do\n\
    sleep 2\n\
    done\n\
    echo "✅ Kafka listo!"\n\
    \n\
    echo "🚀 Iniciando Consumer..."\n\
    python consumer.py\n\
    ' > /app/start.sh && chmod +x /app/start.sh

ENV PYTHONUNBUFFERED=1

CMD ["/app/start.sh"]