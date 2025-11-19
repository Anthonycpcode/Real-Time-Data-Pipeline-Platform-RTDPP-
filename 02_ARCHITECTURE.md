# 🏗️ Arquitectura del Pipeline P-FACTORIA

## 📊 Diagrama de Flujo Completo

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          P-FACTORIA DATA PIPELINE                            │
└─────────────────────────────────────────────────────────────────────────────┘

    ┌──────────────┐
    │   GENERADOR  │  
    │   (Faker)    │  Genera datos aleatorios
    │  Python 3.12 │  ~100 msg/segundo
    └──────┬───────┘  Incluye errores simulados
           │
           │ JSON
           ▼
    ┌──────────────┐
    │    KAFKA     │  Message Broker
    │  Topic:      │  Streaming en tiempo real
    │ random-data  │  Desacopla productores/consumidores
    └──────┬───────┘
           │
           │ Consume
           ▼
    ┌──────────────┐
    │   CONSUMER   │  
    │   MongoDB    │  Lee de Kafka
    │              │  Sin validación
    └──────┬───────┘  Persiste todo
           │
           │ Insert
           ▼
┌──────────────────────┐
│   MONGODB ATLAS      │  DATA LAKE (Almacenamiento Crudo)
│  ╔═══════════════╗  │  ✓ Todos los datos (válidos + inválidos)
│  ║ random_data   ║  │  ✓ Sin transformación
│  ║ Collection    ║  │  ✓ Metadata de Kafka incluida
│  ╚═══════════════╝  │  ✓ Schema flexible (NoSQL)
└──────────┬───────────┘
           │
           │ Extract
           ▼
    ┌──────────────┐
    │ ETL SERVICE  │  
    │              │  1. Extract: Lee MongoDB
    │  Transform   │  2. Transform: Valida con Pydantic
    │   Validate   │  3. Load: Inserta en Supabase
    │    Load      │  
    └──────┬───────┘  Filtra ~5% datos inválidos
           │
           │ Insert (Relational)
           ▼
┌─────────────────────────────────────────────────────────────────┐
│                     SUPABASE (PostgreSQL)                        │
│                 DATA WAREHOUSE (Datos Limpios)                   │
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   persons    │  │  locations   │  │  companies   │         │
│  ├──────────────┤  ├──────────────┤  ├──────────────┤         │
│  │ id           │  │ id           │  │ id           │         │
│  │ passport ◄───┼──┤ person_id    │  │ name         │         │
│  │ name         │  │ city         │  │ industry     │         │
│  │ email        │  │ address      │  └──────▲───────┘         │
│  │ phone        │  │ ipv4         │         │                  │
│  └──────▲───────┘  └──────────────┘         │                  │
│         │                                    │                  │
│         │          ┌──────────────┐          │                  │
│         │          │ employments  │          │                  │
│         │          ├──────────────┤          │                  │
│         └──────────┤ person_id    │          │                  │
│                    │ company_id   ├──────────┘                  │
│                    │ job_title    │                             │
│                    │ hire_date    │                             │
│                    │ salary       │                             │
│                    └──────────────┘                             │
│                                                                  │
│                    ┌──────────────┐                             │
│                    │bank_accounts │                             │
│                    ├──────────────┤                             │
│         ┌──────────┤ person_id    │                             │
│         │          │ iban         │                             │
│         │          │ balance      │                             │
│         │          └──────────────┘                             │
│         │                                                        │
│         └─────────── Relaciones con Foreign Keys                │
│                                                                  │
│  ┌─────────────────────────────────────────────────────┐       │
│  │            VISTAS ANALÍTICAS                         │       │
│  ├─────────────────────────────────────────────────────┤       │
│  │ v_persons_current_job      - Datos completos        │       │
│  │ v_company_stats            - Métricas por empresa   │       │
│  │ v_geographic_distribution  - Distribución por país  │       │
│  └─────────────────────────────────────────────────────┘       │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Ciclo de Vida de los Datos

### 1️⃣ Generación (datagen/)
```python
{
  "personal_data": {
    "passport": "AA1234567",
    "email": "user@example.com",
    "name": "John",
    "last_name": "Doe"
  },
  "location": {
    "city": "Madrid",
    "address": "Calle Mayor 1"
  },
  "professional_data": {
    "company": "Tech Corp",
    "job_title": "Engineer",
    "hire_date": "2024-01-15",
    "salary": 50000
  },
  "bank_data": {
    "iban": "ES7921000813030123456789"
  },
  "net_data": {
    "ipv4": "192.168.1.1"
  }
}
```

### 2️⃣ Streaming (Kafka)
```
Topic: random-data
Partition: 0
Offset: 12345
Timestamp: 2024-11-17T10:30:00Z
Message: {...JSON data...}
```

### 3️⃣ Data Lake (MongoDB Atlas)
```json
{
  "_id": ObjectId("..."),
  "personal_data": {...},
  "location": {...},
  "professional_data": {...},
  "bank_data": {...},
  "net_data": {...},
  "kafka_metadata": {
    "topic": "random-data",
    "partition": 0,
    "offset": 12345,
    "timestamp": "2024-11-17T10:30:00Z"
  },
  "ingestion_timestamp": ISODate("2024-11-17T10:30:00Z")
}
```

### 4️⃣ Transformación ETL
```python
# Validación con Pydantic
✅ passport="AA1234567" → Formato válido
✅ iban="ES7921000813..." → IBAN válido
✅ email="user@example.com" → Email válido
✅ ipv4="192.168.1.1" → IPv4 válido
✅ hire_date > birth_date → Consistente

❌ passport="XY999" → RECHAZADO (formato inválido)
❌ iban="XX1234" → RECHAZADO (IBAN inválido)
```

### 5️⃣ Data Warehouse (Supabase)
```sql
-- persons table
INSERT INTO persons (passport, name, last_name, email, phone_number)
VALUES ('AA1234567', 'John', 'Doe', 'user@example.com', '+34...');

-- locations table
INSERT INTO locations (person_id, city, address, ipv4)
VALUES (1, 'Madrid', 'Calle Mayor 1', '192.168.1.1');

-- employments table (relaciona person ↔ company)
INSERT INTO employments (person_id, company_id, job_title, hire_date, salary)
VALUES (1, 5, 'Engineer', '2024-01-15', 50000);
```

---

## 📦 Tecnologías por Capa

```
┌────────────────────────────────────────────────────┐
│ CAPA                 │ TECNOLOGÍA                  │
├────────────────────────────────────────────────────┤
│ Generación          │ Python 3.12 + Faker         │
│ Streaming           │ Apache Kafka 7.5            │
│ Orquestación        │ Docker Compose              │
│ Data Lake           │ MongoDB Atlas (Cloud NoSQL) │
│ ETL                 │ Python + Pydantic           │
│ Data Warehouse      │ Supabase (PostgreSQL)       │
│ Validación          │ Pydantic Models             │
│ Análisis            │ PostgreSQL Views            │
└────────────────────────────────────────────────────┘
```

---

## 🔐 Modelo de Datos Relacional (Supabase)

```sql
persons (1) ──────┐
    │             │
    │ (1:1)       │ (1:1)
    │             │
    ▼             ▼
locations     bank_accounts
                  
persons (1) ────> (N) employments (N) ────> (1) companies
    └─── Una persona puede tener múltiples empleos
    └─── Múltiples personas pueden trabajar en la misma empresa
```

### Constraints y Validaciones

```sql
persons:
  ✓ passport UNIQUE (no duplicados)
  ✓ email formato válido
  ✓ sex IN ('M', 'F', 'ND')

locations:
  ✓ person_id FOREIGN KEY → persons(id)
  ✓ ipv4 formato IPv4 válido

companies:
  ✓ name NOT NULL

employments:
  ✓ person_id FOREIGN KEY → persons(id)
  ✓ company_id FOREIGN KEY → companies(id)
  ✓ salary > 0
  ✓ hire_date <= CURRENT_DATE

bank_accounts:
  ✓ person_id FOREIGN KEY → persons(id)
  ✓ iban UNIQUE (no duplicados)
  ✓ balance >= 0
```

---

## 📊 Vistas Analíticas (Supabase)

### Vista 1: Personas con Trabajo Actual
```sql
CREATE VIEW v_persons_current_job AS
SELECT 
    p.passport,
    p.name || ' ' || p.last_name AS full_name,
    p.email,
    c.name AS company_name,
    e.job_title,
    e.salary,
    l.city,
    l.address
FROM persons p
LEFT JOIN employments e ON p.id = e.person_id
LEFT JOIN companies c ON e.company_id = c.id
LEFT JOIN locations l ON p.id = l.person_id;
```

### Vista 2: Estadísticas por Empresa
```sql
CREATE VIEW v_company_stats AS
SELECT 
    c.name AS company_name,
    c.industry,
    COUNT(e.person_id) AS employee_count,
    AVG(e.salary) AS avg_salary,
    SUM(e.salary) AS total_payroll
FROM companies c
LEFT JOIN employments e ON c.id = e.company_id
GROUP BY c.id, c.name, c.industry;
```

### Vista 3: Distribución Geográfica
```sql
CREATE VIEW v_geographic_distribution AS
SELECT 
    l.city,
    COUNT(DISTINCT p.id) AS person_count,
    AVG(e.salary) AS avg_salary
FROM locations l
JOIN persons p ON l.person_id = p.id
LEFT JOIN employments e ON p.id = e.person_id
GROUP BY l.city
ORDER BY person_count DESC;
```

---

## ⚙️ Configuración de Infraestructura

### Docker Compose Services

```yaml
services:
  zookeeper:     # Coordinación Kafka
  kafka:         # Message broker
  random_generator:  # Producer
  mongo_consumer:    # Consumer → MongoDB
  etl_service:       # ETL → Supabase
```

### Puertos Expuestos

```
22181  → Zookeeper
29092  → Kafka (localhost)
9092   → Kafka (internal)
```

### Variables de Entorno (.env)

```properties
# MongoDB Atlas (Data Lake)
MONGODB_URI=mongodb+srv://...
DB_NAME=G5-Data-Engineer
COLLECTION_NAME=random_data

# Kafka
KAFKA_TOPIC=random-data
KAFKA_SERVERS=kafka:9092

# Supabase (Data Warehouse)
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJ...
```

---

## 🎯 Patrones de Diseño Aplicados

### 1. **Lambda Architecture**
- Batch Layer: MongoDB (historical data)
- Speed Layer: Kafka (real-time streaming)
- Serving Layer: Supabase (analytics)

### 2. **ELT vs ETL**
- Usamos **ETL** (Extract → Transform → Load)
- Transformación centralizada en ETL Service
- Data Lake almacena raw, DW almacena cleaned

### 3. **Schema-on-Read vs Schema-on-Write**
- Data Lake: Schema-on-Read (NoSQL flexible)
- Data Warehouse: Schema-on-Write (SQL estricto)

### 4. **Medallion Architecture**
- Bronze: MongoDB (raw data)
- Silver: (skip, hacemos transformación directa)
- Gold: Supabase (curated data + views)

---

## 🚀 Escalabilidad y Performance

### Throughput Actual
```
Generador:     ~100 mensajes/segundo
Kafka:         ~1,000,000 mensajes/segundo (capacidad)
MongoDB:       ~100 inserciones/segundo
ETL:           ~100-200 registros/segundo
Supabase:      ~50-100 inserciones/segundo
```

### Cuellos de Botella
1. **ETL Validation**: Pydantic es CPU-intensive
2. **Supabase Inserts**: Network latency
3. **MongoDB Queries**: Falta de índices en raw collection

### Optimizaciones Posibles
- [ ] ETL paralelo (multiprocessing)
- [ ] Batch inserts en Supabase (bulk)
- [ ] Cache de empresas ya insertadas
- [ ] Índices en MongoDB para queries ETL
- [ ] Stream processing (Apache Flink/Spark)

---

## 📚 Casos de Uso

### 1. **Análisis en Tiempo Real**
```sql
-- ¿Cuántas personas hay en Madrid?
SELECT city, COUNT(*) FROM locations 
WHERE city = 'Madrid' GROUP BY city;
```

### 2. **Business Intelligence**
```sql
-- Top 10 empresas por nómina total
SELECT * FROM v_company_stats 
ORDER BY total_payroll DESC LIMIT 10;
```

### 3. **Data Quality Monitoring**
```python
# % de datos válidos
valid_rate = valid_records / total_records * 100
# Típico: 95-97%
```

### 4. **Auditoría y Trazabilidad**
```javascript
// MongoDB guarda metadata de Kafka
{
  "kafka_metadata": {
    "topic": "random-data",
    "partition": 0,
    "offset": 12345,
    "timestamp": "2024-11-17T10:30:00Z"
  }
}
```

---

**Última actualización:** 17 de noviembre de 2025
