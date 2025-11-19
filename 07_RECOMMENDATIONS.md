# 🎯 Recomendaciones para Modelo de Datos Optimizado

## 📊 Estado Actual vs Modelo Recomendado

### 🔴 Problema Actual: Datos Distribuidos en 5 Tablas

```
persons (100 registros)
├── locations (100 registros)
├── employments (100 registros)
│   └── companies (100 registros)
└── bank_accounts (100 registros)
```

**Problema:** Para obtener toda la información de una persona necesitas 5 JOINs.

---

## ✅ Solución Recomendada: Tabla Única Desnormalizada

### Opción 1: **Tabla Consolidada Simple** (RECOMENDADA)

```sql
-- Eliminar tablas actuales
DROP TABLE IF EXISTS bank_accounts CASCADE;
DROP TABLE IF EXISTS employments CASCADE;
DROP TABLE IF EXISTS locations CASCADE;
DROP TABLE IF EXISTS companies CASCADE;
DROP TABLE IF EXISTS persons CASCADE;

-- Crear tabla única con todos los datos
CREATE TABLE person_data (
    -- Identificador único
    id SERIAL PRIMARY KEY,
    
    -- 👤 Datos Personales
    passport VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    full_name VARCHAR(200) GENERATED ALWAYS AS (name || ' ' || last_name) STORED,
    sex CHAR(2) CHECK (sex IN ('M', 'F', 'ND')),
    email VARCHAR(255) NOT NULL,
    phone_number VARCHAR(50),
    
    -- 📍 Datos de Ubicación
    city VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    ipv4 VARCHAR(15),
    
    -- 🏢 Datos Profesionales
    company_name VARCHAR(255) NOT NULL,
    company_address TEXT,
    company_phone VARCHAR(50),
    company_email VARCHAR(255),
    job_title VARCHAR(200) NOT NULL,
    
    -- 💰 Datos Bancarios
    iban VARCHAR(34) UNIQUE NOT NULL,
    salary DECIMAL(12, 2),
    currency VARCHAR(3) DEFAULT 'EUR',
    
    -- 📅 Metadatos
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Índices para búsquedas rápidas
CREATE INDEX idx_person_data_passport ON person_data(passport);
CREATE INDEX idx_person_data_email ON person_data(email);
CREATE INDEX idx_person_data_iban ON person_data(iban);
CREATE INDEX idx_person_data_city ON person_data(city);
CREATE INDEX idx_person_data_company ON person_data(company_name);
CREATE INDEX idx_person_data_fullname ON person_data(full_name);
```

### ✅ Ventajas de la Tabla Única

1. **🚀 Rendimiento:** 
   - NO necesitas JOINs
   - Queries simples: `SELECT * FROM person_data WHERE passport = 'XXX'`
   - Lectura ultra-rápida

2. **💡 Simplicidad:**
   - Un solo `INSERT` por persona
   - Un solo `UPDATE` por persona
   - Más fácil de mantener

3. **📊 Consultas directas:**
   ```sql
   -- Toda la información de una persona
   SELECT * FROM person_data WHERE passport = '123456789';
   
   -- Personas por ciudad
   SELECT * FROM person_data WHERE city = 'Madrid';
   
   -- Personas por empresa
   SELECT * FROM person_data WHERE company_name LIKE '%Tech%';
   
   -- Salarios promedio por ciudad
   SELECT city, AVG(salary) FROM person_data GROUP BY city;
   ```

4. **🔍 Data Warehouse ideal:**
   - Columnar storage (Supabase usa PostgreSQL)
   - Perfecto para análisis OLAP
   - Sin overhead de relaciones

---

## 🔧 Opción 2: Tabla con JSONB (Más Flexible)

Si necesitas máxima flexibilidad:

```sql
CREATE TABLE person_data_flex (
    id SERIAL PRIMARY KEY,
    passport VARCHAR(50) UNIQUE NOT NULL,
    
    -- Datos básicos normalizados
    name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL,
    
    -- Datos flexibles en JSON
    personal_data JSONB,
    location_data JSONB,
    professional_data JSONB,
    banking_data JSONB,
    network_data JSONB,
    
    created_at TIMESTAMP DEFAULT NOW()
);

-- Índices GIN para JSONB (búsqueda rápida en JSON)
CREATE INDEX idx_person_flex_personal ON person_data_flex USING GIN (personal_data);
CREATE INDEX idx_person_flex_location ON person_data_flex USING GIN (location_data);
CREATE INDEX idx_person_flex_professional ON person_data_flex USING GIN (professional_data);
```

**Uso:**
```sql
-- Insertar
INSERT INTO person_data_flex (passport, name, last_name, email, location_data)
VALUES (
    '123456789',
    'John',
    'Doe',
    'john@email.com',
    '{"city": "Madrid", "address": "Calle X", "ipv4": "192.168.1.1"}'::jsonb
);

-- Buscar por ciudad en JSON
SELECT * FROM person_data_flex 
WHERE location_data->>'city' = 'Madrid';
```

---

## 🎯 Recomendación Final

### Para tu caso: **USAR OPCIÓN 1 (Tabla Consolidada Simple)**

**Razones:**

1. ✅ Tienes esquema de datos fijo (no cambia)
2. ✅ Necesitas rendimiento de lectura rápida
3. ✅ Análisis y reportes simples
4. ✅ No necesitas relaciones muchos-a-muchos (1 persona = 1 trabajo = 1 cuenta)
5. ✅ Data Warehouse típico (OLAP)

---

## 📝 Script de Migración Completo

```sql
-- ============================================================================
-- SCRIPT DE MIGRACIÓN: 5 Tablas → 1 Tabla Consolidada
-- ============================================================================

-- Paso 1: Crear tabla temporal con datos actuales (BACKUP)
CREATE TABLE persons_backup AS 
SELECT 
    p.passport,
    p.name,
    p.last_name,
    p.sex,
    p.email,
    p.phone_number,
    l.city,
    l.address,
    l.ipv4,
    c.name AS company_name,
    c.address AS company_address,
    c.phone_number AS company_phone,
    c.email AS company_email,
    e.job_title,
    ba.iban,
    ba.salary,
    ba.currency
FROM persons p
LEFT JOIN locations l ON p.id = l.person_id
LEFT JOIN employments e ON p.id = e.person_id
LEFT JOIN companies c ON e.company_id = c.id
LEFT JOIN bank_accounts ba ON p.id = ba.person_id;

-- Paso 2: Eliminar tablas viejas
DROP TABLE IF EXISTS bank_accounts CASCADE;
DROP TABLE IF EXISTS employments CASCADE;
DROP TABLE IF EXISTS locations CASCADE;
DROP TABLE IF EXISTS companies CASCADE;
DROP TABLE IF EXISTS persons CASCADE;

-- Paso 3: Crear nueva tabla
CREATE TABLE person_data (
    id SERIAL PRIMARY KEY,
    passport VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    full_name VARCHAR(200) GENERATED ALWAYS AS (name || ' ' || last_name) STORED,
    sex CHAR(2) CHECK (sex IN ('M', 'F', 'ND')),
    email VARCHAR(255) NOT NULL,
    phone_number VARCHAR(50),
    city VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    ipv4 VARCHAR(15),
    company_name VARCHAR(255) NOT NULL,
    company_address TEXT,
    company_phone VARCHAR(50),
    company_email VARCHAR(255),
    job_title VARCHAR(200) NOT NULL,
    iban VARCHAR(34) UNIQUE NOT NULL,
    salary DECIMAL(12, 2),
    currency VARCHAR(3) DEFAULT 'EUR',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Paso 4: Migrar datos del backup
INSERT INTO person_data (
    passport, name, last_name, sex, email, phone_number,
    city, address, ipv4,
    company_name, company_address, company_phone, company_email, job_title,
    iban, salary, currency
)
SELECT 
    passport, name, last_name, sex, email, phone_number,
    city, address, ipv4,
    company_name, company_address, company_phone, company_email, job_title,
    iban, salary, currency
FROM persons_backup;

-- Paso 5: Crear índices
CREATE INDEX idx_person_data_passport ON person_data(passport);
CREATE INDEX idx_person_data_email ON person_data(email);
CREATE INDEX idx_person_data_iban ON person_data(iban);
CREATE INDEX idx_person_data_city ON person_data(city);
CREATE INDEX idx_person_data_company ON person_data(company_name);
CREATE INDEX idx_person_data_fullname ON person_data(full_name);

-- Paso 6: Verificar migración
SELECT COUNT(*) AS total_persons FROM person_data;

-- Paso 7: (OPCIONAL) Eliminar backup si todo está OK
-- DROP TABLE persons_backup;
```

---

## 🔄 Actualizar ETL Service

Necesitas modificar `etl-service/etl_service.py` para insertar en la nueva tabla:

```python
def insert_person_data(self, doc: MongoDocument) -> bool:
    """Inserta todos los datos de una persona en una sola tabla"""
    try:
        # Verificar si ya existe
        existing = self.supabase.table('person_data').select('id').eq(
            'passport', doc.personal_data.passport
        ).execute()
        
        if existing.data:
            logger.info(f"⏭️  Persona ya existe: {doc.personal_data.passport}")
            return False
        
        # Preparar datos
        person_data = {
            # Personal
            'passport': doc.personal_data.passport,
            'name': doc.personal_data.name,
            'last_name': doc.personal_data.last_name,
            'sex': doc.personal_data.sex,
            'email': doc.personal_data.email,
            'phone_number': doc.personal_data.phone_number,
            
            # Location
            'city': doc.location.city,
            'address': doc.location.address,
            'ipv4': doc.net_data.ipv4,
            
            # Professional
            'company_name': doc.professional_data.company_name,
            'company_address': doc.professional_data.company_address,
            'company_phone': doc.professional_data.company_phone,
            'company_email': doc.professional_data.company_email,
            'job_title': doc.professional_data.job_title,
            
            # Banking
            'iban': doc.banking_data.iban,
            'salary': float(doc.banking_data.salary),
            'currency': doc.banking_data.currency
        }
        
        # Insertar TODO en una sola operación
        self.supabase.table('person_data').insert(person_data).execute()
        logger.info(f"✅ Datos completos insertados: {doc.personal_data.passport}")
        return True
        
    except Exception as e:
        logger.error(f"❌ Error insertando persona: {e}")
        return False
```

---

## 📊 Comparativa de Rendimiento

| Operación | 5 Tablas (Actual) | 1 Tabla (Recomendada) |
|-----------|-------------------|------------------------|
| Insertar 1 persona | 5 INSERTs | 1 INSERT ✅ |
| Leer 1 persona | 5 JOINs | 1 SELECT ✅ |
| Buscar por ciudad | 2 JOINs | WHERE city ✅ |
| Analítica (AVG salary) | 3 JOINs + GROUP BY | GROUP BY ✅ |
| Mantenimiento | Complejo 🔴 | Simple ✅ |

---

## 🎯 Próximos Pasos

1. **Ejecutar script de migración** en Supabase SQL Editor
2. **Actualizar `etl_service.py`** con nuevo método de inserción
3. **Actualizar `models.py`** (opcional, puede seguir igual para validación)
4. **Probar ETL** con nuevo modelo
5. **Comparar rendimiento** (será mucho más rápido)

---

## 💡 Nota Importante

Esta es la arquitectura correcta para un **Data Warehouse**:
- ✅ Datos desnormalizados (tabla ancha)
- ✅ Optimizado para lectura
- ✅ Ideal para análisis y reportes
- ✅ Evita JOINs costosos

Tu **Data Lake** (MongoDB) sigue con datos crudos.
Tu **Data Warehouse** (Supabase) tiene datos limpios y consolidados.

