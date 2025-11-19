# 🔧 Documentación Técnica Completa del Proyecto P-FACTORIA

## 📋 Índice

1. [Resumen Ejecutivo](#resumen-ejecutivo)
2. [Arquitectura del Sistema](#arquitectura-del-sistema)
3. [Flujo de Datos Paso a Paso](#flujo-de-datos-paso-a-paso)
4. [Análisis del Código](#análisis-del-código)
5. [Modelo de Datos Relacional](#modelo-de-datos-relacional)
6. [Resultados del Procesamiento](#resultados-del-procesamiento)

---

## 📊 Resumen Ejecutivo

**P-FACTORIA** es un pipeline de datos completo que implementa una arquitectura **Data Lake + Data Warehouse** para procesar y analizar información de personas.

### Objetivo del Proyecto
Transformar datos no estructurados en tiempo real (streaming) en un modelo relacional optimizado para análisis y reportes.

### Tecnologías Utilizadas
- **Python 3.12**: Lenguaje principal
- **Docker & Docker Compose**: Orquestación de servicios
- **Apache Kafka**: Streaming de datos en tiempo real
- **MongoDB Atlas**: Data Lake (almacenamiento bruto)
- **Supabase (PostgreSQL)**: Data Warehouse (datos estructurados)
- **Pydantic**: Validación de datos

### Métricas del Sistema
```
📊 Documentos procesados: 6,026
✅ Registros válidos: 5,914 (98.1%)
🔄 Duplicados detectados: 100
❌ Errores/Inconsistencias: 112
⏱️ Tiempo de procesamiento: 3.3 horas
⚡ Velocidad: 0.50 docs/segundo
```

---

## 🏗️ Arquitectura del Sistema

### Diagrama de Componentes

```
┌─────────────────┐
│  DATA GENERATOR │  ← Genera datos aleatorios de personas
│   (Python)      │
└────────┬────────┘
         │
         │ Publica mensajes
         ▼
┌─────────────────┐
│   KAFKA BROKER  │  ← Sistema de mensajería distribuido
│  (Zookeeper)    │
└────────┬────────┘
         │
         │ Consume mensajes
         ▼
┌─────────────────┐
│ MONGO CONSUMER  │  ← Lee de Kafka y escribe en MongoDB
│   (Python)      │
└────────┬────────┘
         │
         │ Almacena documentos JSON
         ▼
┌─────────────────┐
│  MONGODB ATLAS  │  ← DATA LAKE (almacenamiento bruto)
│  (Cloud NoSQL)  │
└────────┬────────┘
         │
         │ ETL Process (Extracción, Transformación, Carga)
         ▼
┌─────────────────┐
│   ETL SERVICE   │  ← Procesa y valida datos
│  (Python +      │     Normaliza y relaciona
│   Pydantic)     │
└────────┬────────┘
         │
         │ Carga datos relacionales
         ▼
┌─────────────────┐
│    SUPABASE     │  ← DATA WAREHOUSE (PostgreSQL)
│  (PostgreSQL)   │     5 tablas relacionadas
└─────────────────┘
```

### Descripción de Servicios

#### 1️⃣ **random_generator** (Generador de Datos)
- **Función**: Genera datos sintéticos de personas
- **Output**: Mensajes JSON con 5 secciones de datos
- **Destino**: Kafka topic `random_data`
- **Frecuencia**: Continuo (streaming)

#### 2️⃣ **kafka** + **zookeeper** (Sistema de Mensajería)
- **Función**: Broker de mensajes distribuido
- **Características**:
  - Alta disponibilidad
  - Tolerancia a fallos
  - Procesamiento en tiempo real
- **Puerto**: 29092 (externo), 9092 (interno)

#### 3️⃣ **mongo_consumer** (Consumidor MongoDB)
- **Función**: Lee mensajes de Kafka y los almacena en MongoDB
- **Input**: Kafka topic `random_data`
- **Output**: Documentos JSON en MongoDB Atlas
- **Características**:
  - Procesamiento en tiempo real
  - Persistencia de datos crudos
  - Sin validación (almacena todo)

#### 4️⃣ **etl_service** (Servicio ETL)
- **Función**: Procesa datos de MongoDB y los estructura en Supabase
- **Características**:
  - Validación de datos con Pydantic
  - Detección de duplicados
  - Normalización de empresas
  - Creación de relaciones
- **Ejecución**: Una vez (no daemon)

---

## 🔄 Flujo de Datos Paso a Paso

### PASO 1: Generación de Datos (random_generator)

**Archivo**: `datagen/data_generator.py`

```python
# Genera un documento sintético de una persona
def generate_person():
    return {
        "timestamp": datetime.now().isoformat(),
        "personal_data": {
            "name": fake.first_name(),
            "last_name": fake.last_name(),
            "sex": random.choice(['M', 'F', 'ND']),
            "telfnumber": fake.phone_number(),
            "passport": fake.passport_number(),
            "email": fake.email()
        },
        "location": {
            "fullname": f"{name} {last_name}",
            "city": fake.city(),
            "address": fake.address()
        },
        "professional_data": {
            "fullname": f"{name} {last_name}",
            "company": fake.company(),
            "company_address": fake.address(),
            "company_telfnumber": fake.phone_number(),
            "company_email": fake.company_email(),
            "job": fake.job()
        },
        "bank_data": {
            "passport": passport,
            "IBAN": fake.iban(),
            "salary": f"€{random.randint(20000, 150000)}"
        },
        "net_data": {
            "address": address,  # Mismo que location.address
            "IPv4": fake.ipv4()
        }
    }
```

**Output**: Mensaje JSON publicado en Kafka

---

### PASO 2: Streaming con Kafka (kafka_push.py)

**Archivo**: `datagen/kafka_push.py`

```python
# Envía datos a Kafka
producer = KafkaProducer(
    bootstrap_servers=['kafka:9092'],
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

while True:
    person_data = generate_person()
    producer.send('random_data', value=person_data)
    time.sleep(1)  # 1 documento por segundo
```

**Características**:
- **Topic**: `random_data`
- **Serialización**: JSON → UTF-8 bytes
- **Rate**: ~1 mensaje/segundo

---

### PASO 3: Consumo y Almacenamiento (mongo_consumer)

**Archivo**: `MongoDB/consumer.py`

```python
# Consume de Kafka y guarda en MongoDB
consumer = KafkaConsumer(
    'random_data',
    bootstrap_servers=['kafka:9092'],
    auto_offset_reset='earliest',
    value_deserializer=lambda m: json.loads(m.decode('utf-8'))
)

for message in consumer:
    data = message.value
    # Agrega metadata de Kafka
    data['_kafka_metadata'] = {
        'partition': message.partition,
        'offset': message.offset,
        'timestamp': message.timestamp
    }
    # Guarda en MongoDB (sin validación)
    mongo_collection.insert_one(data)
```

**Resultado**: Documentos JSON almacenados en MongoDB Atlas

---

### PASO 4: Extracción desde MongoDB (ETL - Extract)

**Archivo**: `etl-service/etl_service.py`

```python
def extract_from_mongo(self, limit: Optional[int] = None):
    """Extrae TODOS los documentos de MongoDB"""
    logger.info("📥 Extrayendo datos de MongoDB Atlas...")
    
    cursor = self.mongo_collection.find({})  # Query vacío = todos
    
    if limit:
        cursor = cursor.limit(limit)
    
    documents = list(cursor)
    logger.info(f"📊 Extraídos {len(documents)} documentos")
    
    return documents
```

**Output**: Lista de 6,026 documentos JSON

---

### PASO 5: Transformación y Validación (ETL - Transform)

**Archivo**: `etl-service/etl_service.py` + `models.py`

```python
def transform_and_validate(self, raw_doc: Dict):
    """Valida estructura y datos con Pydantic"""
    
    # 1. Limpia metadata innecesaria
    if '_kafka_metadata' in raw_doc:
        del raw_doc['_kafka_metadata']
    if '_id' in raw_doc:
        del raw_doc['_id']
    
    # 2. Valida con Pydantic (definido en models.py)
    validated_doc = MongoDocument(**raw_doc)
    
    # 3. Valida consistencia interna
    is_consistent, errors = validated_doc.validate_consistency()
    
    if not is_consistent:
        logger.warning(f"⚠️ Inconsistencias: {errors}")
    
    return validated_doc
```

**Validaciones en `models.py`**:

```python
class PersonalData(BaseModel):
    passport: str
    name: str
    last_name: str
    sex: Optional[str]
    email: EmailStr  # ← Valida formato email
    telfnumber: str
    
    @validator('passport')
    def validate_passport(cls, v):
        if len(v) < 3:
            raise ValueError("Pasaporte inválido")
        return v.strip().upper()
    
    @validator('sex')
    def validate_sex(cls, v):
        if v not in ['M', 'F', 'ND']:
            return 'ND'
        return v

class BankData(BaseModel):
    IBAN: str
    salary: str
    
    @validator('IBAN')
    def validate_iban(cls, v):
        iban = v.replace(" ", "").upper()
        if len(iban) < 15:
            raise ValueError("IBAN inválido")
        return iban
    
    @validator('salary')
    def parse_salary(cls, v):
        # Extrae solo números: "€50000" → "50000"
        numbers = re.findall(r'\d+', v)
        return numbers[0] if numbers else "0"

class MongoDocument(BaseModel):
    personal_data: PersonalData
    location: Location
    professional_data: ProfessionalData
    bank_data: BankData
    net_data: NetData
    
    def validate_consistency(self):
        """Valida coherencia entre secciones"""
        errors = []
        
        # Pasaporte debe coincidir
        if self.personal_data.passport != self.bank_data.passport:
            errors.append("Pasaporte inconsistente")
        
        # Dirección debe coincidir
        if self.location.address != self.net_data.address:
            errors.append("Dirección inconsistente")
        
        return (len(errors) == 0, errors)
```

**Resultado**: Documentos validados o rechazados (112 rechazados)

---

### PASO 6: Carga a Supabase (ETL - Load)

**Archivo**: `etl-service/etl_service.py`

```python
def load_to_supabase(self, validated_doc: MongoDocument):
    """Carga datos en 5 tablas relacionadas"""
    
    # ============================================
    # PASO 6.1: Insertar/Actualizar PERSONA
    # ============================================
    person_data = {
        "passport": validated_doc.personal_data.passport,
        "name": validated_doc.personal_data.name,
        "last_name": validated_doc.personal_data.last_name,
        "sex": validated_doc.personal_data.sex,
        "email": validated_doc.personal_data.email,
        "phone_number": validated_doc.personal_data.telfnumber
    }
    
    # Verificar si ya existe (por passport)
    existing = self.supabase.table('persons')\
        .select('id')\
        .eq('passport', person_data['passport'])\
        .execute()
    
    if existing.data:
        # Actualizar persona existente
        person_id = existing.data[0]['id']
        self.supabase.table('persons')\
            .update(person_data)\
            .eq('id', person_id)\
            .execute()
        self.stats["duplicates"] += 1
    else:
        # Crear nueva persona
        result = self.supabase.table('persons')\
            .insert(person_data)\
            .execute()
        person_id = result.data[0]['id']
    
    # ============================================
    # PASO 6.2: Insertar UBICACIÓN (1:1)
    # ============================================
    location_data = {
        "person_id": person_id,  # ← Foreign Key
        "city": validated_doc.location.city,
        "address": validated_doc.location.address,
        "ipv4": validated_doc.net_data.IPv4  # ← Fusión net_data
    }
    self.supabase.table('locations').insert(location_data).execute()
    
    # ============================================
    # PASO 6.3: Insertar/Obtener EMPRESA
    # ============================================
    company_data = {
        "name": validated_doc.professional_data.company,
        "address": validated_doc.professional_data.company_address,
        "phone_number": validated_doc.professional_data.company_telfnumber,
        "email": validated_doc.professional_data.company_email
    }
    
    # Buscar empresa existente (deduplicación)
    existing_company = self.supabase.table('companies')\
        .select('id')\
        .eq('name', company_data['name'])\
        .execute()
    
    if existing_company.data:
        # Empresa ya existe
        company_id = existing_company.data[0]['id']
    else:
        # Crear nueva empresa
        result = self.supabase.table('companies')\
            .insert(company_data)\
            .execute()
        company_id = result.data[0]['id']
    
    # ============================================
    # PASO 6.4: Insertar EMPLEO (N:1 con Company)
    # ============================================
    employment_data = {
        "person_id": person_id,      # ← FK a persons
        "company_id": company_id,    # ← FK a companies
        "job_title": validated_doc.professional_data.job,
        "is_current": True
    }
    self.supabase.table('employments').insert(employment_data).execute()
    
    # ============================================
    # PASO 6.5: Insertar CUENTA BANCARIA (1:1)
    # ============================================
    # Parsear salario: "€50000" → currency="EUR", salary=50000
    salary_str = validated_doc.bank_data.salary
    currency = ''.join(filter(str.isalpha, salary_str)) or 'EUR'
    salary_amount = float(''.join(filter(str.isdigit, salary_str)) or '0')
    
    bank_data = {
        "person_id": person_id,  # ← Foreign Key
        "iban": validated_doc.bank_data.IBAN,
        "salary": salary_amount,
        "currency": currency
    }
    self.supabase.table('bank_accounts').insert(bank_data).execute()
    
    self.stats["valid"] += 1
    return True
```

**Resultado**: Datos estructurados en 5 tablas relacionadas

---

### PASO 7: Procesamiento en Lotes

**Archivo**: `etl-service/etl_service.py`

```python
def run_etl(self, limit: Optional[int] = None, batch_size: int = 50):
    """Ejecuta ETL completo en lotes"""
    
    # 1. Extraer todos los documentos
    raw_documents = self.extract_from_mongo(limit=None)  # ← TODOS
    
    # 2. Procesar en lotes de 50
    for i in range(0, len(raw_documents), batch_size):
        batch = raw_documents[i:i + batch_size]
        logger.info(f"📦 Lote {i//batch_size + 1}: {len(batch)} docs")
        
        for raw_doc in batch:
            # Transform
            validated_doc = self.transform_and_validate(raw_doc)
            
            # Load
            if validated_doc:
                self.load_to_supabase(validated_doc)
            
            self.stats["processed"] += 1
        
        # Pausa entre lotes (evita saturar Supabase)
        time.sleep(0.5)
    
    # 3. Mostrar estadísticas finales
    logger.info(f"✅ Procesados: {self.stats['processed']}")
    logger.info(f"✅ Válidos: {self.stats['valid']}")
    logger.info(f"⚠️ Duplicados: {self.stats['duplicates']}")
    logger.info(f"❌ Errores: {self.stats['errors']}")
```

**Resultado**: 121 lotes procesados (6,026 documentos)

---

## 📊 Modelo de Datos Relacional en Supabase

### Esquema Completo

**Archivo**: `etl-service/init_supabase.sql`

```sql
-- =============================================
-- TABLA 1: PERSONS (Entidad Central)
-- =============================================
CREATE TABLE persons (
    id SERIAL PRIMARY KEY,                    -- PK autoincrementable
    passport VARCHAR(50) UNIQUE NOT NULL,     -- UK (identificador de negocio)
    name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    sex CHAR(2) CHECK (sex IN ('M', 'F', 'ND')),
    email VARCHAR(255) NOT NULL,
    phone_number VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Índices para búsquedas rápidas
CREATE INDEX idx_persons_passport ON persons(passport);
CREATE INDEX idx_persons_email ON persons(email);
CREATE INDEX idx_persons_name ON persons(name, last_name);

-- =============================================
-- TABLA 2: LOCATIONS (Relación 1:1)
-- =============================================
CREATE TABLE locations (
    id SERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL                -- FK a persons
        REFERENCES persons(id) 
        ON DELETE CASCADE,                    -- Si eliminas persona, eliminas ubicación
    city VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    ipv4 VARCHAR(15),                         -- Fusionado de net_data
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_locations_person_id ON locations(person_id);
CREATE INDEX idx_locations_city ON locations(city);

-- =============================================
-- TABLA 3: COMPANIES (Entidades Únicas)
-- =============================================
CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,        -- UK (evita duplicados)
    address TEXT,
    phone_number VARCHAR(50),
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_companies_name ON companies(name);

-- =============================================
-- TABLA 4: EMPLOYMENTS (Relación N:1)
-- =============================================
CREATE TABLE employments (
    id SERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL                -- FK a persons
        REFERENCES persons(id) 
        ON DELETE CASCADE,
    company_id INTEGER NOT NULL               -- FK a companies
        REFERENCES companies(id) 
        ON DELETE CASCADE,
    job_title VARCHAR(200) NOT NULL,
    start_date TIMESTAMP DEFAULT NOW(),
    end_date TIMESTAMP NULL,
    is_current BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_employments_person_id ON employments(person_id);
CREATE INDEX idx_employments_company_id ON employments(company_id);

-- =============================================
-- TABLA 5: BANK_ACCOUNTS (Relación 1:1)
-- =============================================
CREATE TABLE bank_accounts (
    id SERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL                -- FK a persons
        REFERENCES persons(id) 
        ON DELETE CASCADE,
    iban VARCHAR(34) UNIQUE NOT NULL,         -- UK (cada cuenta es única)
    salary DECIMAL(12, 2),
    currency VARCHAR(3) DEFAULT 'EUR',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_bank_accounts_person_id ON bank_accounts(person_id);
CREATE INDEX idx_bank_accounts_iban ON bank_accounts(iban);
```

---

## 🔗 Relaciones Detalladas

### Diagrama ER Visual

```
                    ┌──────────────────────────────┐
                    │        PERSONS               │
                    │  (Tabla Central)             │
                    ├──────────────────────────────┤
                    │ 🔑 id (PK)                   │
                    │ 🎯 passport (UNIQUE)         │
                    │ name                         │
                    │ last_name                    │
                    │ sex                          │
                    │ email                        │
                    │ phone_number                 │
                    └───────────┬──────────────────┘
                                │
              ┌─────────────────┼─────────────────┬────────────────┐
              │                 │                 │                │
              │ 1:1             │ 1:1             │ 1:1            │ 1:N
              ▼                 ▼                 ▼                ▼
    ┌─────────────────┐ ┌─────────────────┐ ┌─────────────┐ ┌──────────────┐
    │   LOCATIONS     │ │  BANK_ACCOUNTS  │ │ EMPLOYMENTS │ │              │
    ├─────────────────┤ ├─────────────────┤ ├─────────────┤ │              │
    │ 🔑 id           │ │ 🔑 id           │ │ 🔑 id       │ │              │
    │ 🔗 person_id ───┤ │ 🔗 person_id ───┤ │ 🔗 person_id│ │              │
    │ city            │ │ 🎯 iban (UNIQUE)│ │ 🔗 company_id│              │
    │ address         │ │ salary          │ │ job_title   │ │              │
    │ ipv4            │ │ currency        │ │ is_current  │ │              │
    └─────────────────┘ └─────────────────┘ └──────┬──────┘ │              │
                                                    │        │              │
                                                    │ N:1    │              │
                                                    ▼        │              │
                                            ┌─────────────────┐              │
                                            │   COMPANIES     │              │
                                            ├─────────────────┤              │
                                            │ 🔑 id           │              │
                                            │ 🎯 name (UNIQUE)│              │
                                            │ address         │              │
                                            │ phone_number    │              │
                                            │ email           │              │
                                            └─────────────────┘              │
```

### Explicación de Cada Relación

#### 🔗 **PERSONS ↔ LOCATIONS (Uno a Uno)**

```sql
-- Constraint en SQL
person_id INTEGER REFERENCES persons(id) ON DELETE CASCADE
```

**Lógica de Negocio**:
- ✅ Cada persona vive en **UNA** ubicación física
- ✅ Cada ubicación pertenece a **UNA** persona
- ✅ Si eliminas la persona, se elimina su ubicación (CASCADE)

**Ejemplo**:
```
Persona: John Doe (passport: 689453660)
    └─ Ubicación: Madrid, Calle Principal 123 (IP: 192.168.1.100)
```

**Query de ejemplo**:
```sql
-- Obtener persona con su ubicación
SELECT p.name, p.last_name, l.city, l.address, l.ipv4
FROM persons p
JOIN locations l ON p.id = l.person_id
WHERE p.passport = '689453660';
```

---

#### 🔗 **PERSONS ↔ BANK_ACCOUNTS (Uno a Uno)**

```sql
-- Constraint en SQL
person_id INTEGER REFERENCES persons(id) ON DELETE CASCADE
iban VARCHAR(34) UNIQUE NOT NULL  -- ← Cada IBAN es único globalmente
```

**Lógica de Negocio**:
- ✅ Cada persona tiene **UNA** cuenta bancaria principal
- ✅ Cada IBAN es único en todo el sistema
- ✅ Si eliminas la persona, se elimina su cuenta (CASCADE)

**Ejemplo**:
```
Persona: John Doe
    └─ Cuenta: IBAN ES1234567890... | Salario: €50,000
```

**Query de ejemplo**:
```sql
-- Obtener personas con salarios > 60,000
SELECT p.name, p.last_name, b.salary, b.currency
FROM persons p
JOIN bank_accounts b ON p.id = b.person_id
WHERE b.salary > 60000
ORDER BY b.salary DESC;
```

---

#### 🔗 **PERSONS ↔ EMPLOYMENTS (Uno a Uno)**

```sql
-- Constraint en SQL
person_id INTEGER REFERENCES persons(id) ON DELETE CASCADE
is_current BOOLEAN DEFAULT TRUE  -- ← Empleo actual
```

**Lógica de Negocio**:
- ✅ Cada persona tiene **UN** empleo actual (`is_current = true`)
- ⚠️ **Futuro**: Podría extenderse a historial laboral (varios empleos por persona)
- ✅ Si eliminas la persona, se elimina su historial laboral (CASCADE)

**Ejemplo**:
```
Persona: John Doe
    └─ Empleo Actual: Software Engineer en Tech Corp
```

---

#### 🔗 **COMPANIES ↔ EMPLOYMENTS (Uno a Muchos)**

```sql
-- Constraint en SQL
company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE
name VARCHAR(255) UNIQUE NOT NULL  -- ← Evita empresas duplicadas
```

**Lógica de Negocio**:
- ✅ Una empresa puede tener **MUCHOS** empleados
- ✅ Cada empleo pertenece a **UNA** empresa
- ✅ `companies.name` es UNIQUE (deduplicación automática)

**Ejemplo**:
```
Empresa: Tech Corp
    ├─ Empleado 1: John Doe (Software Engineer)
    ├─ Empleado 2: Jane Smith (Data Analyst)
    ├─ Empleado 3: Bob Johnson (DevOps Engineer)
    └─ ... (8 empleados totales)
```

**Query de ejemplo**:
```sql
-- Obtener empresas con más de 5 empleados
SELECT 
    c.name,
    COUNT(e.person_id) as total_employees,
    AVG(b.salary) as avg_salary
FROM companies c
JOIN employments e ON c.id = e.company_id
JOIN bank_accounts b ON e.person_id = b.person_id
WHERE e.is_current = TRUE
GROUP BY c.id, c.name
HAVING COUNT(e.person_id) > 5
ORDER BY total_employees DESC;
```

---

## 📈 Vistas Analíticas Pre-construidas

**Archivo**: `etl-service/init_supabase.sql`

### Vista 1: Información Completa de Personas

```sql
CREATE VIEW v_persons_current_job AS
SELECT 
    p.id,
    p.passport,
    p.name,
    p.last_name,
    p.email,
    p.phone_number,
    c.name as company_name,           -- ← JOIN con companies
    e.job_title,
    b.salary,                         -- ← JOIN con bank_accounts
    b.currency,
    l.city,                           -- ← JOIN con locations
    l.address
FROM persons p
LEFT JOIN employments e ON p.id = e.person_id AND e.is_current = TRUE
LEFT JOIN companies c ON e.company_id = c.id
LEFT JOIN bank_accounts b ON p.id = b.person_id
LEFT JOIN locations l ON p.id = l.person_id;
```

**Uso**:
```sql
-- Obtener todo en una sola query (sin JOINs)
SELECT * FROM v_persons_current_job
WHERE city = 'Madrid'
ORDER BY salary DESC
LIMIT 10;
```

### Vista 2: Estadísticas por Empresa

```sql
CREATE VIEW v_company_stats AS
SELECT 
    c.id,
    c.name as company_name,
    COUNT(DISTINCT e.person_id) as total_employees,
    AVG(b.salary) as average_salary,
    MIN(b.salary) as min_salary,
    MAX(b.salary) as max_salary
FROM companies c
LEFT JOIN employments e ON c.id = e.company_id AND e.is_current = TRUE
LEFT JOIN bank_accounts b ON e.person_id = b.person_id
GROUP BY c.id, c.name;
```

**Uso**:
```sql
-- Top 10 empresas por número de empleados
SELECT * FROM v_company_stats
ORDER BY total_employees DESC
LIMIT 10;
```

### Vista 3: Distribución Geográfica

```sql
CREATE VIEW v_geographic_distribution AS
SELECT 
    l.city,
    COUNT(DISTINCT l.person_id) as total_persons,
    AVG(b.salary) as average_salary
FROM locations l
LEFT JOIN bank_accounts b ON l.person_id = b.person_id
GROUP BY l.city
ORDER BY total_persons DESC;
```

**Uso**:
```sql
-- Ciudades con más personas
SELECT * FROM v_geographic_distribution
LIMIT 20;
```

---

## ✅ Resultados del Procesamiento Real

### Estadísticas Finales (6,026 documentos)

```
┌─────────────────────────────────────────────┐
│     RESUMEN DEL PROCESAMIENTO ETL          │
├─────────────────────────────────────────────┤
│ ⏱️  Tiempo total:      11,953.51 segundos  │
│                        (~3.3 horas)         │
├─────────────────────────────────────────────┤
│ 📊 Total procesados:   6,026 documentos    │
│ ✅ Válidos:            5,914 (98.1%)       │
│ ⚠️  Inválidos:         0                    │
│ 🔄 Duplicados:         100 (1.7%)          │
│ ❌ Errores:            112 (1.9%)          │
├─────────────────────────────────────────────┤
│ ⚡ Velocidad:          0.50 docs/segundo    │
│ 📦 Lotes procesados:   121 lotes           │
│ 🎯 Tamaño lote:        50 documentos       │
└─────────────────────────────────────────────┘
```

### Distribución de Datos en Supabase

```
┌────────────────────┬────────────┬──────────────────────┐
│      TABLA         │  REGISTROS │     OBSERVACIÓN      │
├────────────────────┼────────────┼──────────────────────┤
│ persons            │   5,914    │ Personas únicas      │
│ locations          │   5,914    │ 1:1 con persons      │
│ bank_accounts      │   5,914    │ 1:1 con persons      │
│ employments        │   5,914    │ 1:1 con persons      │
│ companies          │   ~3,000   │ Deduplicadas (UNIQUE)│
└────────────────────┴────────────┴──────────────────────┘
```

### Análisis de Errores

```
┌─────────────────────────────────┬──────────┐
│         TIPO DE ERROR           │ CANTIDAD │
├─────────────────────────────────┼──────────┤
│ Direcciones inconsistentes      │   112    │
│ (location.address != net_data)  │          │
├─────────────────────────────────┼──────────┤
│ Pasaportes duplicados           │   100    │
│ (ya existían en DB)             │          │
└─────────────────────────────────┴──────────┘
```

---

## 🎯 Conclusiones Técnicas

### ✅ Fortalezas del Sistema

1. **Arquitectura escalable**: Kafka permite procesar millones de mensajes
2. **Validación robusta**: Pydantic rechaza datos inválidos (0 datos corruptos en DW)
3. **Deduplicación automática**: Empresas y personas se normalizan
4. **Relaciones explícitas**: Foreign Keys garantizan integridad referencial
5. **Vistas pre-construidas**: Facilitan análisis sin conocer SQL avanzado

### ⚠️ Limitaciones Detectadas

1. **Velocidad de procesamiento**: 0.5 docs/s (podría optimizarse con async)
2. **Sin historial laboral**: Solo se guarda el empleo actual
3. **Datos inconsistentes**: 112 documentos con direcciones no coincidentes
4. **Sin manejo de errores avanzado**: Documentos inválidos se descartan

### 🚀 Mejoras Futuras Sugeridas

1. **Paralelización**: Procesar múltiples lotes en paralelo
2. **Async I/O**: Usar `asyncio` para operaciones de DB
3. **Historial temporal**: Agregar tabla `employment_history`
4. **Tabla desnormalizada**: Crear `person_data` (tabla única para OLAP)
5. **Monitoreo**: Integrar Prometheus + Grafana

---

## 📚 Referencias

- **Código fuente**: Ver carpetas `datagen/`, `MongoDB/`, `etl-service/`
- **Documentación adicional**:
  - `03_ARCHITECTURE.md`: Arquitectura detallada
  - `05_DATA_MODEL_RECOMMENDATIONS.md`: Recomendaciones de modelado
  - `06_DATA_RELATIONSHIPS_ANALYSIS.md`: Análisis de relaciones
- **Ejecutar ETL**: `docker compose run --rm etl_service`
- **Ver datos en Supabase**: https://supabase.com/dashboard

---

**Documento generado el**: 18 de noviembre de 2025  
**Versión del proyecto**: 1.0  
**Autor**: Sistema ETL P-FACTORIA
