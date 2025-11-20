# 🔄 ETL Service: MongoDB Atlas → Supabase

Servicio que extrae datos del **Data Lake (MongoDB Atlas)**, los valida, transforma y carga en el **Data Warehouse (Supabase)**.

## 📋 Arquitectura del Pipeline

```
Generador → Kafka → MongoDB Atlas → ETL Service → Supabase
              ↓         (Data Lake)                (Data Warehouse)
        raw_data      todos los datos         datos limpios
                      sin validar              validados y relacionados
```

## 🎯 Funciones del ETL

1. **Extract**: Lee documentos de MongoDB Atlas
2. **Transform**: 
   - Valida datos con Pydantic
   - Detecta inconsistencias
   - Normaliza formatos
   - Crea relaciones entre entidades
3. **Load**: Inserta en Supabase con manejo de duplicados

## 🏗️ Estructura de Datos

### MongoDB Atlas (Data Lake)
```json
{
  "_id": ObjectId,
  "personal_data": {...},
  "location": {...},
  "professional_data": {...},
  "bank_data": {...},
  "net_data": {...},
  "kafka_metadata": {...}
}
```

### Supabase (Data Warehouse)
Modelo relacional normalizado:
- `persons` (datos personales)
- `locations` (direcciones)
- `companies` (empresas)
- `employments` (relación persona-empresa)
- `bank_accounts` (cuentas bancarias)

## 🚀 Configuración

### 1. Configurar Supabase

1. Crear proyecto en [supabase.com](https://supabase.com)
2. Ir al editor SQL: `SQL Editor` → `New query`
3. Ejecutar el contenido de `init_supabase.sql`
4. Obtener credenciales en: `Settings` → `API`

### 2. Actualizar .env

Edita el archivo `.env` en la raíz del proyecto:

```properties
# MongoDB Atlas (Data Lake)
MONGODB_URI=mongodb+srv://...
DB_NAME=G5-Data-Engineer
COLLECTION_NAME=random_data

# Supabase (Data Warehouse)
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

## 🏃 Ejecución

### Opción 1: Script Manual (Recomendado para testing)

```bash
# Desde la raíz del proyecto
./run-etl.sh
```

Este script:
- ✅ Verifica configuración
- ✅ Crea entorno virtual si no existe
- ✅ Instala dependencias
- ✅ Ejecuta el ETL
- ✅ Muestra estadísticas

### Opción 2: Docker Compose

```bash
# Ejecutar todo el pipeline
docker compose up -d

# Solo el ETL (requiere que mongo_consumer esté corriendo)
docker compose up etl_service
```

### Opción 3: Python directo

```bash
cd etl-service
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
python etl_service.py
```

## 📊 Validaciones Implementadas

El ETL valida:

- ✅ **Passport**: Formato válido (ej: AA1234567)
- ✅ **IBAN**: Formato español válido
- ✅ **Email**: Sintaxis correcta
- ✅ **IPv4**: Dirección IP válida
- ✅ **Fechas**: birth_date < hire_date < today
- ✅ **Edad**: Coherente con birth_date
- ✅ **Salario**: Mayor a 0
- ✅ **Duplicados**: Por passport (primary key)

## 🔍 Vistas Analíticas en Supabase

Después del ETL, puedes ejecutar queries en las vistas:

```sql
-- Personas con su trabajo actual
SELECT * FROM v_persons_current_job LIMIT 10;

-- Estadísticas por empresa
SELECT * FROM v_company_stats ORDER BY employee_count DESC;

-- Distribución geográfica
SELECT * FROM v_geographic_distribution;
```

## 📈 Monitoreo

El ETL muestra estadísticas en tiempo real:

```
📊 Estadísticas ETL:
   ✅ Documentos procesados: 773
   ✅ Registros válidos: 750
   ⚠️  Registros con errores: 23
   🔄 Total insertado en Supabase: 750
```

## 🔧 Troubleshooting

### Error: "Supabase credentials not configured"
→ Verifica que `SUPABASE_URL` y `SUPABASE_KEY` estén en `.env`

### Error: "relation does not exist"
→ Ejecuta `init_supabase.sql` en Supabase

### Error: "duplicate key value violates unique constraint"
→ Normal, el ETL maneja duplicados automáticamente

### No se procesan documentos nuevos
→ El ETL procesa TODOS los documentos cada vez. Para modo incremental, modifica `extract()` para filtrar por timestamp

## 🎨 Próximas Mejoras

- [ ] Modo incremental (solo datos nuevos)
- [ ] Retry logic para fallos de red
- [ ] Streaming ETL (tiempo real)
- [ ] Dashboard de métricas
- [ ] Alertas por email/Slack

## 📝 Logs

Los logs se muestran en stdout con el formato:

```
2024-01-15 10:30:00 - ETLService - INFO - 🌐 Conectando a MongoDB Atlas...
2024-01-15 10:30:01 - ETLService - INFO - ✅ Conexión exitosa a MongoDB
```

## 🤝 Contribuciones

Para modificar validaciones, edita `models.py`.
Para cambiar la lógica ETL, edita `etl_service.py`.
