# 🚀 Quick Start - Frontend Dashboard

## Inicio Rápido (2 pasos)

### **1. Instalar**
```bash
cd frontend
pip install -r requirements.txt
```

### **2. Ejecutar**
```bash
# Opción A: Script automatizado (recomendado)
./start.sh

# Opción B: Manual
streamlit run app.py
```

➜ **Dashboard en:** http://localhost:8501

---

## 📝 Nota Importante

El frontend usa el archivo **`.env` de la raíz del proyecto** (`P-FACTORIA/.env`).

No necesitas crear un `.env` en `frontend/`. Las credenciales de Supabase se leen automáticamente del archivo principal.

---

## Alternativa con Script
```bash
cd frontend
./start.sh
```

---

## Alternativa con Docker
```bash
cd frontend
docker-compose up
```

---

## Desplegar en Render

### **Opción A: UI de Render**
1. Ir a https://render.com/dashboard
2. New → Web Service
3. Conectar repo de GitHub
4. Configurar:
   - **Root Directory:** `frontend`
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true`
5. Agregar Environment Variables:
   - `SUPABASE_URL`
   - `SUPABASE_KEY`
6. Deploy

### **Opción B: Render Blueprint (render.yaml)**
1. Push código a GitHub
2. En Render: New → Blueprint
3. Conectar repo
4. Render detecta `render.yaml` automáticamente
5. Configurar env vars
6. Deploy

---

## Troubleshooting

### "SUPABASE_URL not found"
```bash
# El frontend usa el .env de la raíz del proyecto
# Verifica que P-FACTORIA/.env exista y contenga:
cd ..
cat .env | grep SUPABASE

# Si no existe, agrégalo:
echo "SUPABASE_URL=https://tu-proyecto.supabase.co" >> .env
echo "SUPABASE_KEY=tu-anon-key" >> .env
```

### "Unable to connect to Supabase"
- Verifica que las credenciales sean correctas
- Verifica que el proyecto de Supabase esté activo
- Verifica tu conexión a internet

### Datos no se actualizan
- Usa el botón "🔄 Refrescar datos" en el sidebar
- El caché dura 5 minutos

---

## 7 Casos de Uso Disponibles

1. **📊 Dashboard General** - Métricas principales
2. **👤 Búsqueda de Personas** - Por nombre/email/pasaporte
3. **🏢 Análisis de Empresas** - Ranking y estadísticas
4. **💰 Análisis Salarial** - Distribución y outliers
5. **🌍 Distribución Geográfica** - Por ciudades
6. **📈 Análisis de Empleos** - Puestos y tendencias
7. **🔍 Explorador de Datos** - Consultas directas + CSV

---

## Documentación Completa

Ver [`frontend/README.md`](./frontend/README.md) para:
- Características detalladas
- Optimizaciones técnicas
- Benchmarks de rendimiento
- Casos de uso reales
- Troubleshooting avanzado

---

**¡Listo! 🎉**
