#!/bin/bash

# ============================================================================
# Script de inicio rápido para P-FACTORIA Dashboard
# ============================================================================

echo "🏭 P-FACTORIA Dashboard - Inicio Rápido"
echo "=========================================="
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 no está instalado"
    exit 1
fi

echo "✅ Python 3 encontrado: $(python3 --version)"
echo ""

# Verificar si estamos en el directorio correcto
if [ ! -f "app.py" ]; then
    echo "❌ Error: app.py no encontrado"
    echo "   Ejecuta este script desde el directorio frontend/"
    exit 1
fi

# Verificar archivo .env en la raíz del proyecto
if [ ! -f "../.env" ]; then
    echo "❌ Error: Archivo .env no encontrado en la raíz del proyecto"
    echo "   El frontend usa el archivo .env general del proyecto"
    echo "   Ubicación esperada: P-FACTORIA/.env"
    echo ""
    echo "   Variables necesarias en .env:"
    echo "   - SUPABASE_URL"
    echo "   - SUPABASE_KEY"
    echo ""
    exit 1
fi

echo "✅ Archivo .env encontrado en la raíz del proyecto"
echo ""

# Verificar si las dependencias están instaladas
echo "🔍 Verificando dependencias..."
if ! python3 -c "import streamlit" &> /dev/null; then
    echo "📦 Instalando dependencias..."
    pip3 install -r requirements.txt
else
    echo "✅ Dependencias ya instaladas"
fi

echo ""
echo "🚀 Iniciando P-FACTORIA Dashboard..."
echo "   URL: http://localhost:8501"
echo ""
echo "   Para detener: Ctrl+C"
echo ""

# Cargar variables de entorno desde la raíz del proyecto y ejecutar
export $(cat ../.env | xargs)
streamlit run app.py
