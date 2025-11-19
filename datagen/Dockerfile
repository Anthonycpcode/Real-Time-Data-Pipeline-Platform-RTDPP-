FROM python:3.13-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    gcc \
    netcat-openbsd \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements e instalar dependencias
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Verificar instalación
RUN pip list && python --version

# Copiar código fuente
COPY . .

# Script de espera para Kafka
RUN echo '#!/bin/bash\n\
    echo "🐍 Python version: $(python --version)"\n\
    echo "🔍 Esperando que Kafka esté disponible..."\n\
    until nc -z kafka 9092; do\n\
    echo "⏳ Kafka no está listo - esperando..."\n\
    sleep 2\n\
    done\n\
    echo "✅ Kafka está listo!"\n\
    echo "🎲 Iniciando generador de datos..."\n\
    python kafka_push.py' > /app/wait-for-kafka.sh

RUN chmod +x /app/wait-for-kafka.sh

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

CMD ["/app/wait-for-kafka.sh"]