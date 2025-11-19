# 🔗 Análisis Completo de Relaciones de Tablas en Supabase

## 📋 Índice

1. [Resumen del Modelo de Datos](#resumen-del-modelo-de-datos)
2. [Análisis Detallado por Tabla](#análisis-detallado-por-tabla)
3. [Relaciones y Cardinalidades](#relaciones-y-cardinalidades)
4. [Integridad Referencial](#integridad-referencial)
5. [Queries de Ejemplo](#queries-de-ejemplo)
6. [Optimizaciones e Índices](#optimizaciones-e-índices)
7. [Normalización vs Desnormalización](#normalización-vs-desnormalización)

---

## 🎯 Resumen del Modelo de Datos

### Estructura General

El modelo de datos en Supabase sigue un **diseño relacional normalizado en 3FN (Tercera Forma Normal)** con **5 tablas principales** y **4 relaciones explícitas**.

```
📊 MODELO: Star Schema Modificado
   └─ Tabla de hechos: PERSONS (centro del modelo)
   └─ Tablas dimensionales: LOCATIONS, BANK_ACCOUNTS, EMPLOYMENTS, COMPANIES
```

### Entidades y Relaciones

| Tabla | Tipo | Registros | Descripción |
|-------|------|-----------|-------------|
| **persons** | Fact Table | 5,914 | Entidad central - Información personal |
| **locations** | Dimension | 5,914 | Ubicaciones físicas y virtuales |
| **bank_accounts** | Dimension | 5,914 | Información bancaria y salarios |
| **employments** | Bridge | 5,914 | Relación persona-empresa |
| **companies** | Dimension | ~3,000 | Catálogo de empresas únicas |

### Diagrama ER Completo

```
┌─────────────────────────────────────────────────────────────────┐
│                        MODELO RELACIONAL                        │
│                     Data Warehouse Supabase                     │
└─────────────────────────────────────────────────────────────────┘

                         ┌────────────────────┐
                         │     PERSONS        │  ← TABLA CENTRAL
                         │  (Fact Table)      │
                         ├────────────────────┤
                         │ 🔑 id              │  ← PK (auto)
                         │ 🎯 passport (UK)   │  ← Business Key
                         │ name               │
                         │ last_name          │
                         │ sex                │
                         │ email              │
                         │ phone_number       │
                         │ created_at         │
                         │ updated_at         │
                         └──────┬─────────────┘
                                │
                ┌───────────────┼───────────────┬──────────────┐
                │               │               │              │
                │ 1:1           │ 1:1           │ 1:1          │ 1:N
                │               │               │              │
                ▼               ▼               ▼              ▼
    ┌──────────────────┐ ┌─────────────┐ ┌────────────────┐ ┌─────────────┐
    │   LOCATIONS      │ │BANK_ACCOUNTS│ │  EMPLOYMENTS   │ │             │
    │  (Dimension)     │ │ (Dimension) │ │   (Bridge)     │ │             │
    ├──────────────────┤ ├─────────────┤ ├────────────────┤ │             │
    │ 🔑 id            │ │ 🔑 id       │ │ 🔑 id          │ │             │
    │ 🔗 person_id (FK)│ │ 🔗 person_id│ │ 🔗 person_id   │ │             │
    │ city             │ │ 🎯 iban (UK)│ │ 🔗 company_id  │ │             │
    │ address          │ │ salary      │ │ job_title      │ │             │
    │ ipv4             │ │ currency    │ │ start_date     │ │             │
    │ created_at       │ │ created_at  │ │ end_date       │ │             │
    └──────────────────┘ │ updated_at  │ │ is_current     │ │             │
                         └─────────────┘ │ created_at     │ │             │
                                         └────────┬───────┘ │             │
                                                  │         │             │
                                                  │ N:1     │             │
                                                  ▼         │             │
                                         ┌─────────────────────┐          │
                                         │    COMPANIES        │          │
                                         │   (Dimension)       │          │
                                         ├─────────────────────┤          │
                                         │ 🔑 id               │          │
                                         │ 🎯 name (UK)        │          │
                                         │ address             │          │
                                         │ phone_number        │          │
                                         │ email               │          │
                                         │ created_at          │          │
                                         │ updated_at          │          │
                                         └─────────────────────┘          │
```

**Leyenda**:
- 🔑 **PK**: Primary Key (clave primaria)
- 🎯 **UK**: Unique Key (clave única de negocio)
- 🔗 **FK**: Foreign Key (clave foránea)

---

## 📊 Análisis Detallado por Tabla

### 1. PERSONS (Tabla Central)

**Propósito**: Almacena información personal única de cada individuo.

#### Estructura

```sql
CREATE TABLE persons (
    id SERIAL PRIMARY KEY,                    -- Clave subrogada
    passport VARCHAR(50) UNIQUE NOT NULL,     -- Clave de negocio
    name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    sex CHAR(2) CHECK (sex IN ('M', 'F', 'ND')),
    email VARCHAR(255) NOT NULL,
    phone_number VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

#### Características Clave

| Característica | Detalle |
|----------------|---------|
| **Tipo de tabla** | Fact Table (centro del modelo) |
| **Registros** | 5,914 personas únicas |
| **PK** | `id` (auto-incremental) |
| **UK** | `passport` (identificador de negocio) |
| **Constraints** | `sex` solo puede ser 'M', 'F' o 'ND' |

#### Índices

```sql
-- Búsqueda por pasaporte (UNIQUE implica índice)
CREATE INDEX idx_persons_passport ON persons(passport);

-- Búsqueda por email
CREATE INDEX idx_persons_email ON persons(email);

-- Búsqueda por nombre completo
CREATE INDEX idx_persons_name ON persons(name, last_name);
```

#### Relaciones Salientes

- ✅ **1:1** → `locations` (Una persona, una ubicación)
- ✅ **1:1** → `bank_accounts` (Una persona, una cuenta)
- ✅ **1:1** → `employments` (Una persona, un empleo actual)

#### Ejemplo de Datos

```json
{
  "id": 1,
  "passport": "689453660",
  "name": "John",
  "last_name": "Doe",
  "sex": "M",
  "email": "john.doe@example.com",
  "phone_number": "+1234567890",
  "created_at": "2025-11-18T10:00:00Z",
  "updated_at": "2025-11-18T10:00:00Z"
}
```

---

### 2. LOCATIONS (Tabla Dimensional)

**Propósito**: Almacena ubicaciones físicas y virtuales de las personas.

#### Estructura

```sql
CREATE TABLE locations (
    id SERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
    city VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    ipv4 VARCHAR(15),                         -- Fusionado de net_data
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### Características Clave

| Característica | Detalle |
|----------------|---------|
| **Tipo de tabla** | Dimension (datos descriptivos) |
| **Registros** | 5,914 (1:1 con persons) |
| **PK** | `id` (auto-incremental) |
| **FK** | `person_id` → `persons.id` |
| **Cascade** | `ON DELETE CASCADE` (elimina ubicación si eliminas persona) |

#### Índices

```sql
-- Búsqueda por persona (FK implica índice)
CREATE INDEX idx_locations_person_id ON locations(person_id);

-- Búsqueda por ciudad (para análisis geográficos)
CREATE INDEX idx_locations_city ON locations(city);

-- Búsqueda por IP
CREATE INDEX idx_locations_ipv4 ON locations(ipv4);
```

#### Relaciones Entrantes

- ✅ **N:1** ← `persons` (muchas ubicaciones de una persona, pero solo 1 activa)

#### Fusión de Datos

```
MongoDB:
  - location.city
  - location.address    } → Tabla LOCATIONS
  - net_data.ipv4       }
```

#### Ejemplo de Datos

```json
{
  "id": 1,
  "person_id": 1,
  "city": "Madrid",
  "address": "Calle Principal 123",
  "ipv4": "192.168.1.100",
  "created_at": "2025-11-18T10:00:00Z"
}
```

---

### 3. COMPANIES (Tabla Dimensional)

**Propósito**: Catálogo de empresas únicas (sin duplicados).

#### Estructura

```sql
CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,        -- Clave de negocio única
    address TEXT,
    phone_number VARCHAR(50),
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

#### Características Clave

| Característica | Detalle |
|----------------|---------|
| **Tipo de tabla** | Dimension (entidad compartida) |
| **Registros** | ~3,000 empresas únicas |
| **PK** | `id` (auto-incremental) |
| **UK** | `name` (evita duplicados) |
| **Deduplicación** | Automática por constraint UNIQUE |

#### Índices

```sql
-- Búsqueda por nombre (UNIQUE implica índice)
CREATE INDEX idx_companies_name ON companies(name);

-- Búsqueda por email
CREATE INDEX idx_companies_email ON companies(email);
```

#### Relaciones Salientes

- ✅ **1:N** → `employments` (una empresa, muchos empleados)

#### Lógica de Deduplicación

```python
# En etl_service.py
existing_company = supabase.table('companies')\
    .select('id')\
    .eq('name', company_data['name'])\  # ← Búsqueda por nombre
    .execute()

if existing_company.data:
    company_id = existing_company.data[0]['id']  # ← Reutiliza empresa existente
else:
    result = supabase.table('companies')\
        .insert(company_data)\
        .execute()
    company_id = result.data[0]['id']  # ← Crea nueva empresa
```

#### Ejemplo de Datos

```json
{
  "id": 1,
  "name": "Tech Corp",
  "address": "Business Street 456",
  "phone_number": "+9876543210",
  "email": "info@techcorp.com",
  "created_at": "2025-11-18T10:00:00Z",
  "updated_at": "2025-11-18T10:00:00Z"
}
```

#### Estadísticas

```
Total empresas: ~3,000
Total empleos: 5,914
Ratio: ~2 empleados por empresa (promedio)
Empresa con más empleados: ~15-20 empleados
```

---

### 4. EMPLOYMENTS (Tabla Puente/Bridge)

**Propósito**: Relaciona personas con empresas y sus puestos de trabajo.

#### Estructura

```sql
CREATE TABLE employments (
    id SERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
    company_id INTEGER NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    job_title VARCHAR(200) NOT NULL,
    start_date TIMESTAMP DEFAULT NOW(),
    end_date TIMESTAMP NULL,
    is_current BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### Características Clave

| Característica | Detalle |
|----------------|---------|
| **Tipo de tabla** | Bridge/Fact (relaciona dos dimensiones) |
| **Registros** | 5,914 (1 por persona actualmente) |
| **PK** | `id` (auto-incremental) |
| **FK** | `person_id` → `persons.id`, `company_id` → `companies.id` |
| **Temporal** | `start_date`, `end_date`, `is_current` |

#### Índices

```sql
-- Búsqueda por persona
CREATE INDEX idx_employments_person_id ON employments(person_id);

-- Búsqueda por empresa
CREATE INDEX idx_employments_company_id ON employments(company_id);

-- Filtro por empleos actuales
CREATE INDEX idx_employments_is_current ON employments(is_current);
```

#### Relaciones

- ✅ **N:1** ← `persons` (muchas personas, un empleo cada una)
- ✅ **N:1** ← `companies` (muchos empleos, una empresa)

#### Ejemplo de Datos

```json
{
  "id": 1,
  "person_id": 1,
  "company_id": 1,
  "job_title": "Software Engineer",
  "start_date": "2025-01-15T00:00:00Z",
  "end_date": null,
  "is_current": true,
  "created_at": "2025-11-18T10:00:00Z"
}
```

#### Extensión Futura: Historial Laboral

```sql
-- Actualmente: 1 empleo por persona (is_current = TRUE)
-- Futuro: Múltiples empleos con historial

-- Ejemplo de historial:
person_id: 1
  ├─ employment_1: "Developer" en "Company A" (2020-2022, is_current=false)
  ├─ employment_2: "Senior Dev" en "Company B" (2022-2024, is_current=false)
  └─ employment_3: "Tech Lead" en "Company C" (2024-present, is_current=true)
```

---

### 5. BANK_ACCOUNTS (Tabla Dimensional)

**Propósito**: Información bancaria y salarios de las personas.

#### Estructura

```sql
CREATE TABLE bank_accounts (
    id SERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
    iban VARCHAR(34) UNIQUE NOT NULL,         -- Clave de negocio única
    salary DECIMAL(12, 2),
    currency VARCHAR(3) DEFAULT 'EUR',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

#### Características Clave

| Característica | Detalle |
|----------------|---------|
| **Tipo de tabla** | Dimension (datos financieros) |
| **Registros** | 5,914 (1:1 con persons) |
| **PK** | `id` (auto-incremental) |
| **FK** | `person_id` → `persons.id` |
| **UK** | `iban` (cada IBAN es único globalmente) |

#### Índices

```sql
-- Búsqueda por persona (FK implica índice)
CREATE INDEX idx_bank_accounts_person_id ON bank_accounts(person_id);

-- Búsqueda por IBAN (UNIQUE implica índice)
CREATE INDEX idx_bank_accounts_iban ON bank_accounts(iban);
```

#### Relaciones Entrantes

- ✅ **N:1** ← `persons` (muchas cuentas de una persona, pero solo 1 activa)

#### Procesamiento de Salario

```python
# En etl_service.py
salary_str = "€50000"

# Extraer moneda: "€" → "EUR"
currency = ''.join(filter(str.isalpha, salary_str)) or 'EUR'

# Extraer cantidad: "50000" → 50000.00
salary_amount = float(''.join(filter(str.isdigit, salary_str)))
```

#### Ejemplo de Datos

```json
{
  "id": 1,
  "person_id": 1,
  "iban": "ES1234567890123456789012",
  "salary": 50000.00,
  "currency": "EUR",
  "created_at": "2025-11-18T10:00:00Z",
  "updated_at": "2025-11-18T10:00:00Z"
}
```

#### Distribución de Salarios (Ejemplo)

```
Mínimo: €20,000
Máximo: €150,000
Promedio: ~€60,000
Mediana: ~€55,000
```

---

## 🔗 Relaciones y Cardinalidades

### Tabla de Relaciones

| Relación | Cardinalidad | Tipo | FK | Cascade | Índice |
|----------|--------------|------|----|---------| -------|
| `persons` → `locations` | 1:1 | Obligatoria | `locations.person_id` | ✅ | ✅ |
| `persons` → `bank_accounts` | 1:1 | Obligatoria | `bank_accounts.person_id` | ✅ | ✅ |
| `persons` → `employments` | 1:1 | Opcional | `employments.person_id` | ✅ | ✅ |
| `companies` → `employments` | 1:N | Obligatoria | `employments.company_id` | ✅ | ✅ |

### Explicación Detallada

#### Relación 1: PERSONS → LOCATIONS (1:1)

```sql
ALTER TABLE locations
ADD CONSTRAINT fk_locations_person
FOREIGN KEY (person_id) REFERENCES persons(id)
ON DELETE CASCADE;
```

**Características**:
- ✅ **Obligatoria**: Toda persona debe tener una ubicación
- ✅ **Cascada**: Si eliminas persona, se elimina su ubicación
- ✅ **Índice**: Búsquedas rápidas por `person_id`

**Query de ejemplo**:
```sql
-- Obtener persona con su ubicación
SELECT 
    p.name,
    p.last_name,
    l.city,
    l.address,
    l.ipv4
FROM persons p
INNER JOIN locations l ON p.id = l.person_id
WHERE p.passport = '689453660';
```

**Resultado**:
```
name  | last_name | city    | address              | ipv4
------|-----------|---------|--------------------- |---------------
John  | Doe       | Madrid  | Calle Principal 123  | 192.168.1.100
```

---

#### Relación 2: PERSONS → BANK_ACCOUNTS (1:1)

```sql
ALTER TABLE bank_accounts
ADD CONSTRAINT fk_bank_accounts_person
FOREIGN KEY (person_id) REFERENCES persons(id)
ON DELETE CASCADE;
```

**Características**:
- ✅ **Obligatoria**: Toda persona debe tener una cuenta bancaria
- ✅ **IBAN único**: Cada cuenta es única globalmente
- ✅ **Cascada**: Si eliminas persona, se elimina su cuenta

**Query de ejemplo**:
```sql
-- Top 10 salarios más altos
SELECT 
    p.name,
    p.last_name,
    b.salary,
    b.currency,
    c.name as company_name
FROM persons p
INNER JOIN bank_accounts b ON p.id = b.person_id
INNER JOIN employments e ON p.id = e.person_id
INNER JOIN companies c ON e.company_id = c.id
WHERE e.is_current = TRUE
ORDER BY b.salary DESC
LIMIT 10;
```

---

#### Relación 3: PERSONS → EMPLOYMENTS (1:1)

```sql
ALTER TABLE employments
ADD CONSTRAINT fk_employments_person
FOREIGN KEY (person_id) REFERENCES persons(id)
ON DELETE CASCADE;
```

**Características**:
- ⚠️ **Actualmente 1:1**: Una persona, un empleo (`is_current = TRUE`)
- 🚀 **Futuro 1:N**: Podría extenderse a historial laboral
- ✅ **Cascada**: Si eliminas persona, se elimina su historial

**Query de ejemplo**:
```sql
-- Personas sin empleo actual
SELECT 
    p.name,
    p.last_name,
    p.email
FROM persons p
LEFT JOIN employments e ON p.id = e.person_id AND e.is_current = TRUE
WHERE e.id IS NULL;
```

---

#### Relación 4: COMPANIES → EMPLOYMENTS (1:N)

```sql
ALTER TABLE employments
ADD CONSTRAINT fk_employments_company
FOREIGN KEY (company_id) REFERENCES companies(id)
ON DELETE CASCADE;
```

**Características**:
- ✅ **Uno a Muchos**: Una empresa puede tener múltiples empleados
- ✅ **Deduplicación**: `companies.name` es UNIQUE
- ✅ **Cascada**: Si eliminas empresa, se eliminan sus empleos

**Query de ejemplo**:
```sql
-- Top 10 empresas con más empleados
SELECT 
    c.name,
    COUNT(e.person_id) as total_employees,
    AVG(b.salary) as avg_salary
FROM companies c
INNER JOIN employments e ON c.id = e.company_id
INNER JOIN bank_accounts b ON e.person_id = b.person_id
WHERE e.is_current = TRUE
GROUP BY c.id, c.name
ORDER BY total_employees DESC
LIMIT 10;
```

**Resultado (ejemplo)**:
```
company_name        | total_employees | avg_salary
--------------------|-----------------|------------
Tech Innovations    | 18              | 72,500.00
Global Solutions    | 15              | 68,000.00
Data Analytics Corp | 12              | 85,000.00
...
```

---

## 🛡️ Integridad Referencial

### Constraints Implementados

#### 1. Primary Keys (PKs)

```sql
-- Todas las tablas tienen PK auto-incremental
ALTER TABLE persons ADD PRIMARY KEY (id);
ALTER TABLE locations ADD PRIMARY KEY (id);
ALTER TABLE companies ADD PRIMARY KEY (id);
ALTER TABLE employments ADD PRIMARY KEY (id);
ALTER TABLE bank_accounts ADD PRIMARY KEY (id);
```

**Ventajas**:
- ✅ Garantiza unicidad de registros
- ✅ Optimiza JOINs
- ✅ Facilita referencias cruzadas

---

#### 2. Foreign Keys (FKs) con CASCADE

```sql
-- Si eliminas persona, se eliminan datos relacionados
ON DELETE CASCADE
```

**Tablas con CASCADE**:
- `locations.person_id` → `persons.id`
- `employments.person_id` → `persons.id`
- `employments.company_id` → `companies.id`
- `bank_accounts.person_id` → `persons.id`

**Ejemplo práctico**:
```sql
-- Eliminar persona (elimina automáticamente location, employment, bank_account)
DELETE FROM persons WHERE passport = '689453660';

-- Registros eliminados:
-- ✅ 1 registro en persons
-- ✅ 1 registro en locations (CASCADE)
-- ✅ 1 registro en employments (CASCADE)
-- ✅ 1 registro en bank_accounts (CASCADE)
```

---

#### 3. Unique Constraints (UKs)

```sql
-- Evita duplicados
ALTER TABLE persons ADD CONSTRAINT uk_persons_passport UNIQUE (passport);
ALTER TABLE companies ADD CONSTRAINT uk_companies_name UNIQUE (name);
ALTER TABLE bank_accounts ADD CONSTRAINT uk_bank_accounts_iban UNIQUE (iban);
```

**Ventajas**:
- ✅ Previene datos duplicados
- ✅ Garantiza claves de negocio únicas
- ✅ Crea índices automáticamente

---

#### 4. Check Constraints

```sql
-- Validación de valores permitidos
ALTER TABLE persons ADD CONSTRAINT chk_persons_sex 
CHECK (sex IN ('M', 'F', 'ND'));
```

---

### Triggers para Actualización Automática

```sql
-- Actualiza 'updated_at' automáticamente
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Aplicar a tablas relevantes
CREATE TRIGGER update_persons_updated_at 
BEFORE UPDATE ON persons
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_companies_updated_at 
BEFORE UPDATE ON companies
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_bank_accounts_updated_at 
BEFORE UPDATE ON bank_accounts
FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
```

---

## 🔍 Queries de Ejemplo

### Query 1: Información Completa de una Persona

```sql
SELECT 
    -- Datos personales
    p.passport,
    p.name,
    p.last_name,
    p.sex,
    p.email,
    p.phone_number,
    
    -- Ubicación
    l.city,
    l.address,
    l.ipv4,
    
    -- Empleo actual
    e.job_title,
    c.name as company_name,
    c.address as company_address,
    
    -- Datos bancarios
    b.iban,
    b.salary,
    b.currency
    
FROM persons p
LEFT JOIN locations l ON p.id = l.person_id
LEFT JOIN employments e ON p.id = e.person_id AND e.is_current = TRUE
LEFT JOIN companies c ON e.company_id = c.id
LEFT JOIN bank_accounts b ON p.id = b.person_id
WHERE p.passport = '689453660';
```

---

### Query 2: Análisis Salarial por Ciudad

```sql
SELECT 
    l.city,
    COUNT(DISTINCT p.id) as total_persons,
    AVG(b.salary) as avg_salary,
    MIN(b.salary) as min_salary,
    MAX(b.salary) as max_salary,
    STDDEV(b.salary) as salary_std_dev
FROM locations l
INNER JOIN persons p ON l.person_id = p.id
INNER JOIN bank_accounts b ON p.id = b.person_id
GROUP BY l.city
HAVING COUNT(DISTINCT p.id) >= 10  -- Solo ciudades con 10+ personas
ORDER BY avg_salary DESC
LIMIT 20;
```

---

### Query 3: Empresas con Mayor Diversidad Salarial

```sql
SELECT 
    c.name as company_name,
    COUNT(e.person_id) as total_employees,
    MIN(b.salary) as min_salary,
    MAX(b.salary) as max_salary,
    (MAX(b.salary) - MIN(b.salary)) as salary_range,
    AVG(b.salary) as avg_salary
FROM companies c
INNER JOIN employments e ON c.id = e.company_id
INNER JOIN bank_accounts b ON e.person_id = b.person_id
WHERE e.is_current = TRUE
GROUP BY c.id, c.name
HAVING COUNT(e.person_id) >= 5
ORDER BY salary_range DESC
LIMIT 10;
```

---

### Query 4: Distribución de Género por Empresa

```sql
SELECT 
    c.name as company_name,
    COUNT(CASE WHEN p.sex = 'M' THEN 1 END) as male_count,
    COUNT(CASE WHEN p.sex = 'F' THEN 1 END) as female_count,
    COUNT(CASE WHEN p.sex = 'ND' THEN 1 END) as nd_count,
    COUNT(*) as total_employees,
    ROUND(100.0 * COUNT(CASE WHEN p.sex = 'F' THEN 1 END) / COUNT(*), 2) as female_percentage
FROM companies c
INNER JOIN employments e ON c.id = e.company_id
INNER JOIN persons p ON e.person_id = p.id
WHERE e.is_current = TRUE
GROUP BY c.id, c.name
HAVING COUNT(*) >= 10
ORDER BY female_percentage DESC;
```

---

### Query 5: Usando Vistas Pre-construidas

```sql
-- Vista 1: Información completa (sin JOINs manuales)
SELECT * FROM v_persons_current_job
WHERE city = 'Madrid'
  AND salary > 50000
ORDER BY salary DESC
LIMIT 20;

-- Vista 2: Estadísticas por empresa
SELECT * FROM v_company_stats
ORDER BY total_employees DESC;

-- Vista 3: Distribución geográfica
SELECT * FROM v_geographic_distribution
WHERE total_persons >= 50;
```

---

## ⚡ Optimizaciones e Índices

### Índices Implementados

```sql
-- PERSONS
CREATE INDEX idx_persons_passport ON persons(passport);      -- UK automático
CREATE INDEX idx_persons_email ON persons(email);
CREATE INDEX idx_persons_name ON persons(name, last_name);   -- Índice compuesto

-- LOCATIONS
CREATE INDEX idx_locations_person_id ON locations(person_id); -- FK automático
CREATE INDEX idx_locations_city ON locations(city);           -- Análisis geográfico
CREATE INDEX idx_locations_ipv4 ON locations(ipv4);

-- COMPANIES
CREATE INDEX idx_companies_name ON companies(name);           -- UK automático
CREATE INDEX idx_companies_email ON companies(email);

-- EMPLOYMENTS
CREATE INDEX idx_employments_person_id ON employments(person_id);   -- FK
CREATE INDEX idx_employments_company_id ON employments(company_id); -- FK
CREATE INDEX idx_employments_is_current ON employments(is_current); -- Filtro

-- BANK_ACCOUNTS
CREATE INDEX idx_bank_accounts_person_id ON bank_accounts(person_id); -- FK
CREATE INDEX idx_bank_accounts_iban ON bank_accounts(iban);           -- UK
```

### Análisis de Performance

```sql
-- Ver plan de ejecución de una query
EXPLAIN ANALYZE
SELECT p.name, l.city, b.salary
FROM persons p
JOIN locations l ON p.id = l.person_id
JOIN bank_accounts b ON p.id = b.person_id
WHERE l.city = 'Madrid'
ORDER BY b.salary DESC
LIMIT 10;
```

**Resultado esperado**:
```
Index Scan using idx_locations_city on locations  (cost=0.28..8.30)
  → Nested Loop  (cost=0.56..16.60)
    → Index Scan using idx_locations_person_id on persons
    → Index Scan using idx_bank_accounts_person_id on bank_accounts
```

---

## 🔄 Normalización vs Desnormalización

### Modelo Actual: Normalizado (3FN)

**Ventajas**:
- ✅ Sin redundancia de datos
- ✅ Fácil actualización
- ✅ Integridad referencial
- ✅ Espacio optimizado

**Desventajas**:
- ⚠️ Múltiples JOINs requeridos
- ⚠️ Queries más complejas
- ⚠️ Menor velocidad en análisis OLAP

---

### Alternativa: Modelo Desnormalizado (Tabla Única)

**Propuesta** (ver `05_DATA_MODEL_RECOMMENDATIONS.md`):

```sql
CREATE TABLE person_data (
    id SERIAL PRIMARY KEY,
    
    -- Personal
    passport VARCHAR(50) UNIQUE,
    name VARCHAR(100),
    last_name VARCHAR(100),
    sex CHAR(2),
    email VARCHAR(255),
    phone_number VARCHAR(50),
    
    -- Location
    city VARCHAR(100),
    address TEXT,
    ipv4 VARCHAR(15),
    
    -- Professional
    company_name VARCHAR(255),
    company_address TEXT,
    company_phone VARCHAR(50),
    company_email VARCHAR(255),
    job_title VARCHAR(200),
    
    -- Banking
    iban VARCHAR(34) UNIQUE,
    salary DECIMAL(12, 2),
    currency VARCHAR(3)
);
```

**Ventajas**:
- ✅ **0 JOINs** necesarios
- ✅ Queries ultra rápidas
- ✅ Ideal para Data Warehouse (OLAP)
- ✅ Refleja estructura de MongoDB

**Desventajas**:
- ❌ Duplicación de datos de empresas
- ❌ Mayor espacio en disco
- ❌ Actualizaciones más complejas

---

### Comparativa

| Aspecto | Normalizado (5 tablas) | Desnormalizado (1 tabla) |
|---------|------------------------|--------------------------|
| **JOINs** | 4-5 por query completa | 0 (todo en una tabla) |
| **Espacio** | ~50 MB (estimado) | ~80 MB (redundancia) |
| **Velocidad lectura** | Media (con índices) | Muy rápida |
| **Velocidad escritura** | Rápida | Media (más columnas) |
| **Actualizaciones** | Fácil (sin redundancia) | Difícil (múltiples registros) |
| **Uso ideal** | OLTP (transacciones) | OLAP (análisis) |

---

## 📈 Conclusiones

### ✅ Modelo Actual es Ideal Para:

1. **Integridad de datos**: Foreign Keys garantizan consistencia
2. **Evitar duplicados**: Empresas únicas, IBANs únicos
3. **Escalabilidad futura**: Fácil agregar historial laboral
4. **Actualizaciones frecuentes**: Normalización facilita cambios

### 🚀 Mejoras Futuras Recomendadas:

1. **Tabla desnormalizada adicional**: Para análisis rápidos
2. **Particionamiento**: Si crece a millones de registros
3. **Índices parciales**: Para queries específicas frecuentes
4. **Materialized Views**: Para reportes complejos

### 📊 Estadísticas Finales:

```
Total registros: 26,742
├─ persons: 5,914 (22%)
├─ locations: 5,914 (22%)
├─ bank_accounts: 5,914 (22%)
├─ employments: 5,914 (22%)
└─ companies: 3,086 (12%)

Relaciones: 4 explícitas
Índices: 15 totales
Constraints: 12 (PKs + FKs + UKs)
```

---

**Documento generado el**: 18 de noviembre de 2025  
**Versión**: 1.0  
**Basado en**: Procesamiento de 6,026 documentos de MongoDB
