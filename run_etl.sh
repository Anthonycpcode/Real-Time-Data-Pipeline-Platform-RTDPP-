#!/bin/bash
# Script para ejecutar el ETL Service manualmente (fuera de Docker)

echo "🚀 Ejecutando ETL Service (MongoDB Atlas → Supabase)"
echo "================================================"
echo ""

# Verificar que existe el .env
if [ ! -f .env ]; then
    echo "❌ Error: No se encuentra el archivo .env"
    exit 1
fi

# Cargar variables de entorno
export $(cat .env | grep -v '^#' | grep -v '^//' | xargs)

# Verificar credenciales de Supabase
if [ "$SUPABASE_URL" = "https://tu-proyecto.supabase.co" ] || [ -z "$SUPABASE_URL" ]; then
    echo "⚠️  ADVERTENCIA: Las credenciales de Supabase no están configuradas"
    echo ""
    echo "Por favor:"
    echo "1. Crea un proyecto en https://supabase.com"
    echo "2. Ejecuta el script init_supabase.sql en el editor SQL de Supabase"
    echo "3. Obtén tu URL y API Key de: Settings → API"
    echo "4. Actualiza el archivo .env con tus credenciales"
    echo ""
    read -p "¿Deseas continuar de todos modos? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Instalar dependencias si es necesario
if [ ! -d "etl-service/venv" ]; then
    echo "📦 Creando entorno virtual..."
    cd etl-service
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ..
else
    cd etl-service
    source venv/bin/activate
    cd ..
fi

# Ejecutar ETL
echo "⚙️  Iniciando proceso ETL..."
echo ""
cd etl-service
python etl_service.py
ETL_EXIT_CODE=$?
cd ..

echo ""
if [ $ETL_EXIT_CODE -eq 0 ]; then
    echo "✅ ETL completado exitosamente"
else
    echo "❌ ETL terminó con errores (código: $ETL_EXIT_CODE)"
fi

exit $ETL_EXIT_CODE
