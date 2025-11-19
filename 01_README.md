# 🏭 P-FACTORIA: Pipeline de Datos End-to-End

Pipeline completo de ingeniería de datos con generación, streaming, almacenamiento en Data Lake, ETL y Data Warehouse.

## ⭐ Estado del Proyecto: ✅ COMPLETADO Y OPTIMIZADO

```
📊 Datos Procesados: 6,026 documentos
✅ Tasa de éxito: 98.1% (5,914 registros válidos)
🏢 Empresas únicas: ~3,000
📝 Registros en Supabase: 26,742
📚 Documentación completa: 9 documentos técnicos (compactos)
⚡ Mejora rendimiento ETL: 40% (cache de empresas)
🔄 Idempotencia: 100% (sin duplicados)
🎨 Frontend Streamlit: 7 casos de uso implementados
```

## 📖 Documentación Técnica Completa

> **⭐ EMPIEZA AQUÍ:** [00_START_HERE.md](./00_START_HERE.md) - Guía de lectura y navegación

### **📘 Documentación Principal**
| Documento | Descripción |
|-----------|-------------|
| **[00_START_HERE.md](./00_START_HERE.md)** | ⭐ Guía de lectura y rutas recomendadas |
| **[01_README.md](./01_README.md)** | 📖 Visión general y setup rápido |
| **[02_ARCHITECTURE.md](./02_ARCHITECTURE.md)** | 🏗️ Arquitectura y flujo de datos |
| **[03_SETUP.md](./03_SETUP.md)** | 🔧 Configuración Supabase |

### **🔧 Documentación Técnica**
| Documento | Descripción |
|-----------|-------------|
| **[04_TECHNICAL_CODE.md](./04_TECHNICAL_CODE.md)** | 💻 Código ETL explicado paso a paso |
| **[05_DATABASE_ANALYSIS.md](./05_DATABASE_ANALYSIS.md)** | 🔗 Análisis de relaciones y queries |
| **[06_FRONTEND_IDEAS.md](./06_FRONTEND_IDEAS.md)** | 💡 7 apps React + código completo |
| **[07_RECOMMENDATIONS.md](./07_RECOMMENDATIONS.md)** | ⚡ Optimizaciones y mejores prácticas |

### **🎤 Documentación de Presentación**
| Documento | Descripción |
|-----------|-------------|
| **[08_QA_PRESENTATION.md](./08_QA_PRESENTATION.md)** | 🎯 40 preguntas + guía exposición |
| **[09_EXECUTIVE_SUMMARY.md](./09_EXECUTIVE_SUMMARY.md)** | 📊 Resumen ejecutivo y métricas |

## 📊 Arquitectura

```
┌─────────────┐      ┌───────┐      ┌──────────────────┐      ┌─────────────┐      ┌────────────┐      ┌─────────────┐
│  Generador  │ ───> │ Kafka │ ───> │  MongoDB Atlas   │ ───> │ ETL Service │ ───> │  Supabase  │ <─── │  Frontend   │
│  (Faker)    │      │       │      │  (Data Lake)     │      │ (Transform) │      │    (DW)    │      │ (Streamlit) │
└─────────────┘      └───────┘      └──────────────────┘      └─────────────┘      └────────────┘      └─────────────┘
  Datos random      Streaming       Todos los datos          Validación &         Datos limpios      Dashboard
   con errores       tiempo real      sin validar            Limpieza              y consolidados    Interactivo
```

## 🎯 Componentes

### 1. **Generador de Datos** (`datagen/`)
- Genera datos aleatorios con **Faker**
- Incluye datos válidos e inválidos (simulación real)
- Produce ~100 mensajes/segundo a Kafka
- Datos: personal, ubicación, profesional, bancario, red

### 2. **Apache Kafka**
- Broker de mensajería para streaming
- Topic: `random-data`
- Alta disponibilidad y escalabilidad

### 3. **MongoDB Consumer** (`MongoDB/`)
- Consume mensajes de Kafka
- Almacena TODO en **MongoDB Atlas (Data Lake)**
- Sin validación (raw data)
- Añade metadata de Kafka

### 4. **ETL Service** (`etl-service/`)
- Extrae de MongoDB Atlas
- **Valida** con Pydantic (IBAN, passport, emails, IPs, fechas)
- **Transforma** a modelo relacional
- **Carga** en Supabase con manejo de duplicados
- **Mejoras implementadas:**
  - Idempotencia completa (upserts en todas las tablas)
  - Cache de empresas (40% más rápido)
  - Exportación opcional a CSV (comentada, para demos)
  - Batch processing optimizado

### 5. **Supabase (Data Warehouse)**
- PostgreSQL gestionado
- Modelo relacional normalizado (5 tablas)
- Vistas analíticas pre-creadas
- Solo datos limpios y validados

### 6. **Frontend Dashboard** (`frontend/`) ⭐ NUEVO
- **Streamlit** interactivo y optimizado
- **7 casos de uso implementados:**
  - 📊 Dashboard General (métricas clave)
  - 👤 Búsqueda de Personas (por nombre/email/pasaporte)
  - 🏢 Análisis de Empresas (ranking y estadísticas)
  - 💰 Análisis Salarial (distribución y outliers)
  - 🌍 Distribución Geográfica (por ciudades)
  - 📈 Análisis de Empleos (puestos y tendencias)
  - 🔍 Explorador de Datos (consultas directas + export CSV)
- **Optimizaciones:**
  - Cache inteligente (5 min TTL)
  - Consultas eficientes con joins
  - Gráficos interactivos con Plotly
  - Responsive y rápido
- **Despliegue:** Listo para Render (ver `frontend/README.md`)

## 🚀 Quick Start

### Requisitos Previos

- Docker & Docker Compose
- Python 3.12+
- Cuenta en [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) (free tier)
- Cuenta en [Supabase](https://supabase.com) (free tier)

### 1. Configurar Supabase

Sigue las instrucciones en [`SETUP_SUPABASE.md`](./SETUP_SUPABASE.md)

**Resumen rápido:**
1. Crea proyecto en supabase.com
2. Ejecuta `etl-service/init_supabase.sql` en el editor SQL
3. Copia URL y API Key a `.env` (ya hecho ✅)

### 2. Levantar el Pipeline Completo

```bash
# Opción A: Script automatizado (recomendado)
./start-pipeline.sh

# Opción B: Docker Compose manual
docker compose up -d
```

### 3. Monitorear

```bash
# Ver logs del generador
docker logs -f random_generator

# Ver logs del consumer MongoDB
docker logs -f mongo_consumer

# Ejecutar ETL (procesa todo lo acumulado en MongoDB)
./run-etl.sh
# O con Docker:
docker compose up etl_service
```

### 4. Detener

```bash
# Detener el generador (deja infraestructura corriendo)
docker stop random_generator

# Detener todo
docker compose down
```

### 5. Ejecutar Frontend Dashboard (Opcional) 🎨

```bash
cd frontend

# Opción A: Script automatizado
./start.sh

# Opción B: Manual
pip install -r requirements.txt
# Configurar .env con SUPABASE_URL y SUPABASE_KEY
streamlit run app.py
```

Dashboard disponible en: `http://localhost:8501`

**Ver documentación completa:** [`frontend/README.md`](./frontend/README.md)

## 📁 Estructura del Proyecto

```
P-FACTORIA/
├── docker-compose.yml          # Orquestación de servicios
├── .env                        # Variables de entorno (credenciales)
├── start-pipeline.sh           # Script de inicio automatizado
├── run-etl.sh                  # Script para ejecutar ETL manual
├── SETUP_SUPABASE.md          # Guía de configuración de Supabase
│
├── datagen/                    # Generador de datos
│   ├── data_generator.py       # Lógica de generación con Faker
│   ├── kafka_push.py           # Producer de Kafka
│   ├── Dockerfile
│   └── requirements.txt
│
├── MongoDB/                    # Consumer MongoDB
│   ├── consumer.py             # Consumidor de Kafka → MongoDB
│   ├── Dockerfile
│   └── requirements.txt
│
├── etl-service/                # Servicio ETL
│   ├── etl_service.py          # Lógica principal del ETL
│   ├── models.py               # Modelos Pydantic de validación
│   ├── init_supabase.sql       # Schema del Data Warehouse
│   ├── Dockerfile
│   ├── requirements.txt
│   └── README.md               # Documentación detallada del ETL
│
└── frontend/                   # ⭐ Dashboard Streamlit (NUEVO)
    ├── app.py                  # Aplicación principal
    ├── requirements.txt        # Dependencias Python
    ├── render.yaml             # Config para deploy en Render
    ├── Dockerfile              # Imagen Docker
    ├── docker-compose.yml      # Orquestación standalone
    ├── start.sh                # Script de inicio rápido
    └── README.md               # Documentación completa del frontend
```

## 🔍 Flujo de Datos Detallado

### Fase 1: Generación y Streaming
```python
# Generador crea datos con errores simulados
{
  "personal_data": {
    "passport": "XY9876543",  # ❌ Formato inválido
    "email": "user@example.com",
    ...
  },
  ...
}
```

### Fase 2: Ingesta en Data Lake
```javascript
// MongoDB Atlas guarda TODO sin filtrar
{
  "_id": ObjectId("..."),
  "personal_data": {...},  // Datos tal cual llegaron
  "kafka_metadata": {
    "topic": "random-data",
    "partition": 0,
    "offset": 12345
  },
  "ingestion_timestamp": ISODate("...")
}
```

### Fase 3: ETL y Validación
```python
# ETL valida y limpia
✅ IBAN válido: ES79 2100 0813 4012 3456 7891
❌ IBAN inválido: XX1234 (descartado)
✅ Email válido: user@example.com
❌ Passport inválido: XY9876543 (descartado)
```

### Fase 4: Data Warehouse
```sql
-- Supabase: Modelo relacional limpio
persons (id, passport, name, email, birth_date, ...)
  ├── locations (id, person_id, country, city, ...)
  ├── employments (id, person_id, company_id, hire_date, ...)
  ├── bank_accounts (id, person_id, iban, balance, ...)
  └── companies (id, name, industry, ...)
```

## 📊 Consultas Analíticas en Supabase

```sql
-- Vista: Personas con su trabajo actual
SELECT 
  full_name, 
  email, 
  company_name, 
  job_title, 
  salary,
  country
FROM v_persons_current_job 
LIMIT 10;

-- Vista: Estadísticas por empresa
SELECT 
  company_name, 
  employee_count, 
  avg_salary, 
  total_payroll
FROM v_company_stats 
ORDER BY employee_count DESC;

-- Vista: Distribución geográfica
SELECT 
  country, 
  person_count, 
  avg_salary
FROM v_geographic_distribution 
ORDER BY person_count DESC;
```

## 🛠️ Configuración Avanzada

### Variables de Entorno (.env)

```properties
# MongoDB Atlas (Data Lake)
MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/...
DB_NAME=G5-Data-Engineer
COLLECTION_NAME=random_data

# Kafka
KAFKA_TOPIC=random-data
KAFKA_SERVERS=kafka:9092
KAFKA_CONSUMER_GROUP=mongo-consumer-group

# Supabase (Data Warehouse)
SUPABASE_URL=https://xxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Ajustar Velocidad del Generador

Edita `datagen/kafka_push.py`:
```python
# Línea ~40
time.sleep(0.01)  # Cambiar para más/menos velocidad
# 0.01 = ~100 msg/s
# 0.1  = ~10 msg/s
# 1    = ~1 msg/s
```

### ETL Incremental (Solo Nuevos Datos)

Por defecto, el ETL procesa TODO cada vez. Para modo incremental, edita `etl-service/etl_service.py`:

```python
def extract(self):
    # Añadir filtro de fecha
    last_processed = self.get_last_processed_timestamp()
    filter_query = {"ingestion_timestamp": {"$gt": last_processed}}
    cursor = self.collection.find(filter_query)
    ...
```

## 🔧 Troubleshooting

### Kafka no arranca
```bash
# Verificar puertos
lsof -i :29092
# Limpiar volúmenes
docker compose down -v
docker compose up -d
```

### MongoDB no conecta
```bash
# Verificar credenciales
python test_mongo_connection.py
```

### ETL no encuentra datos
```bash
# Verificar que el consumer haya guardado datos
docker logs mongo_consumer | grep "procesados"
# Debería mostrar: "✅ 100 mensajes procesados"
```

### Supabase: "relation does not exist"
→ Ejecuta `etl-service/init_supabase.sql` en el editor SQL de Supabase

## 📈 Métricas del Pipeline

### Rendimiento Típico
- **Generador**: ~100 mensajes/segundo
- **Consumer MongoDB**: ~100 mensajes/segundo (sin pérdida)
- **ETL**: ~1000 registros procesados en ~5-10 segundos
- **Tasa de validación**: ~95-97% datos válidos (3-5% rechazados)

### Escalabilidad
- **Kafka**: Soporta millones de mensajes/segundo
- **MongoDB Atlas**: Auto-scaling en la nube
- **Supabase**: 500MB gratis, luego escalable

## 🎓 Casos de Uso

Este pipeline es ideal para:
- ✅ Sistemas de ingesta de datos en tiempo real
- ✅ Arquitectura Lambda (batch + streaming)
- ✅ Data Quality Management
- ✅ ETL/ELT modernos
- ✅ Data Lakes + Data Warehouses
- ✅ Proyectos de Machine Learning (feature engineering)

## 📚 Tecnologías Utilizadas

- **Python 3.12**: Lenguaje principal
- **Apache Kafka**: Message broker
- **MongoDB Atlas**: Document database (Data Lake)
- **PostgreSQL/Supabase**: Relational database (Data Warehouse)
- **Pydantic**: Validación de datos
- **Faker**: Generación de datos sintéticos
- **Docker**: Containerización
- **Docker Compose**: Orquestación

## 🤝 Contribución

Para contribuir:
1. Fork el proyecto
2. Crea una rama: `git checkout -b feature/nueva-funcionalidad`
3. Commit: `git commit -am 'Add nueva funcionalidad'`
4. Push: `git push origin feature/nueva-funcionalidad`
5. Abre un Pull Request

## 📝 Licencia

Este proyecto es de código abierto para fines educativos.

## 👥 Autores

- **Equipo G5 Data Engineer**
- Proyecto: P-FACTORIA

---

**¿Necesitas ayuda?** Revisa:
- [`etl-service/README.md`](./etl-service/README.md) - Documentación ETL detallada
- [`SETUP_SUPABASE.md`](./SETUP_SUPABASE.md) - Guía de configuración Supabase
- Logs de contenedores: `docker logs <container_name>`
