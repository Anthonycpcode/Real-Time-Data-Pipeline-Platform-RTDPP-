# 📋 Resumen Ejecutivo - Proyecto P-FACTORIA

## 🎯 Visión General del Proyecto

**P-FACTORIA** es un pipeline de datos end-to-end que implementa una arquitectura moderna de **Data Lake + Data Warehouse** para procesar, estructurar y analizar información de personas en tiempo real.

### Estado Actual: ✅ COMPLETADO

```
📊 Datos Procesados:
├─ 6,026 documentos de MongoDB → Supabase
├─ 5,914 personas únicas (98.1% éxito)
├─ ~3,000 empresas deduplicadas
└─ 5 tablas relacionales estructuradas
```

---

## 🏗️ Arquitectura Implementada

```
┌────────────┐     ┌───────┐     ┌─────────┐     ┌─────────┐     ┌──────────┐
│   PYTHON   │────▶│ KAFKA │────▶│ MONGODB │────▶│   ETL   │────▶│ SUPABASE │
│ DataGen    │     │Broker │     │  Atlas  │     │ Service │     │PostgreSQL│
│ (Faker)    │     │       │     │(Data Lake)    │ (Pydantic)    │  (DW)   │
└────────────┘     └───────┘     └─────────┘     └─────────┘     └──────────┘
   Streaming         Queue        NoSQL (JSON)     Validación     Relacional
   1 doc/seg        Real-time     Sin estructura   + Transform    5 tablas
```

### Tecnologías Utilizadas

| Capa | Tecnología | Propósito |
|------|------------|-----------|
| **Generación** | Python + Faker | Datos sintéticos realistas |
| **Streaming** | Kafka + Zookeeper | Mensajería distribuida en tiempo real |
| **Data Lake** | MongoDB Atlas | Almacenamiento bruto (JSON) |
| **ETL** | Python + Pydantic | Validación, transformación, carga |
| **Data Warehouse** | Supabase (PostgreSQL) | Datos estructurados relacionales |
| **Orquestación** | Docker Compose | Gestión de servicios |

---

## 📊 Modelo de Datos Relacional

### Estructura de 5 Tablas

```
              PERSONS (5,914) ← Tabla Central
                    │
    ┌───────────────┼───────────────┬──────────┐
    │               │               │          │
    ▼               ▼               ▼          ▼
LOCATIONS     BANK_ACCOUNTS    EMPLOYMENTS   (N:1)
  (5,914)        (5,914)         (5,914)       │
   1:1            1:1             1:1          │
                                               ▼
                                          COMPANIES
                                            (~3,000)
```

### Relaciones Implementadas

| Relación | Tipo | Descripción |
|----------|------|-------------|
| **PERSONS → LOCATIONS** | 1:1 | Cada persona tiene una ubicación física + IP |
| **PERSONS → BANK_ACCOUNTS** | 1:1 | Cada persona tiene una cuenta bancaria |
| **PERSONS → EMPLOYMENTS** | 1:1 | Cada persona tiene un empleo actual |
| **COMPANIES → EMPLOYMENTS** | 1:N | Una empresa tiene muchos empleados |

### Características Clave

- ✅ **Normalizado (3FN)**: Sin redundancia de datos
- ✅ **Integridad Referencial**: Foreign Keys con CASCADE
- ✅ **Claves Únicas**: `passport`, `iban`, `company.name`
- ✅ **Índices Optimizados**: 15 índices para búsquedas rápidas
- ✅ **Vistas Pre-construidas**: 3 vistas para análisis

---

## 🔄 Flujo ETL Detallado

### Paso a Paso

#### 1️⃣ **EXTRACT** (Extracción desde MongoDB)

```python
# Extrae TODOS los documentos (sin límite)
documents = mongo_collection.find({})
# Resultado: 6,026 documentos JSON
```

**Datos crudos extraídos**:
```json
{
  "personal_data": { "passport": "...", "name": "...", ... },
  "location": { "city": "...", "address": "...", ... },
  "professional_data": { "company": "...", "job": "...", ... },
  "bank_data": { "IBAN": "...", "salary": "...", ... },
  "net_data": { "IPv4": "...", "address": "...", ... }
}
```

---

#### 2️⃣ **TRANSFORM** (Validación y Transformación)

```python
# Validación con Pydantic
validated_doc = MongoDocument(**raw_doc)

# Validaciones aplicadas:
# ✅ Formato de email válido
# ✅ IBAN válido (15+ caracteres)
# ✅ Pasaporte único
# ✅ IPv4 válida
# ✅ Salario parseado: "€50000" → 50000.00
```

**Validaciones de Consistencia**:
- ✅ `personal_data.passport` == `bank_data.passport`
- ✅ `location.address` == `net_data.address`
- ✅ `fullname` consistente entre secciones

**Resultado**:
- ✅ 5,914 documentos válidos (98.1%)
- ⚠️ 112 documentos rechazados (inconsistencias)
- 🔄 100 documentos duplicados detectados

---

#### 3️⃣ **LOAD** (Carga a Supabase)

**Proceso de inserción por documento**:

```python
# 1. Insertar/Actualizar PERSONA
person_id = insert_person(validated_doc.personal_data)

# 2. Insertar UBICACIÓN (1:1)
insert_location(person_id, validated_doc.location, validated_doc.net_data)

# 3. Obtener/Crear EMPRESA (deduplicación)
company_id = get_or_create_company(validated_doc.professional_data)

# 4. Insertar EMPLEO (N:1 con company)
insert_employment(person_id, company_id, validated_doc.professional_data)

# 5. Insertar CUENTA BANCARIA (1:1)
insert_bank_account(person_id, validated_doc.bank_data)
```

**Resultado por documento**: 4-5 inserts en Supabase (1 persona + relaciones)

---

### Estadísticas de Procesamiento

```
┌───────────────────────────────────────────────────────────┐
│              RESUMEN DEL PROCESAMIENTO ETL               │
├───────────────────────────────────────────────────────────┤
│ ⏱️  Tiempo total:           11,953.51 seg (~3.3 horas)  │
│ 📊 Total procesados:        6,026 documentos             │
│ ✅ Válidos insertados:      5,914 (98.1%)               │
│ 🔄 Duplicados detectados:   100 (1.7%)                  │
│ ❌ Errores/Rechazados:      112 (1.9%)                  │
│ ⚡ Velocidad promedio:      0.50 docs/segundo            │
│ 📦 Lotes procesados:        121 lotes (50 docs cada uno)│
├───────────────────────────────────────────────────────────┤
│              DISTRIBUCIÓN EN SUPABASE                     │
├───────────────────────────────────────────────────────────┤
│ 👥 persons:                 5,914 registros              │
│ 📍 locations:               5,914 registros              │
│ 🏢 companies:               ~3,000 registros (únicas)    │
│ 💼 employments:             5,914 registros              │
│ 💰 bank_accounts:           5,914 registros              │
├───────────────────────────────────────────────────────────┤
│ 📊 Total registros:         ~26,742                      │
└───────────────────────────────────────────────────────────┘
```

---

## 🔗 Análisis de Relaciones de Datos

### ¿Por Qué Este Modelo?

#### ✅ **Ventajas del Modelo Normalizado**

1. **Sin Redundancia**
   ```
   Antes (MongoDB): "Tech Corp" aparece 18 veces (una por empleado)
   Ahora (Supabase): "Tech Corp" aparece 1 vez en tabla companies
   → Ahorro de espacio: ~60% menos datos duplicados
   ```

2. **Fácil Actualización**
   ```sql
   -- Cambiar dirección de empresa (actualiza para todos los empleados)
   UPDATE companies SET address = 'New Address' WHERE name = 'Tech Corp';
   -- ✅ 18 empleados actualizados automáticamente
   ```

3. **Integridad Referencial**
   ```sql
   -- Si eliminas persona, se eliminan automáticamente:
   DELETE FROM persons WHERE passport = '689453660';
   -- ✅ location (CASCADE)
   -- ✅ employment (CASCADE)
   -- ✅ bank_account (CASCADE)
   ```

4. **Consultas Complejas**
   ```sql
   -- Top 10 empresas con mayor salario promedio
   SELECT 
     c.name,
     COUNT(e.person_id) as employees,
     AVG(b.salary) as avg_salary
   FROM companies c
   JOIN employments e ON c.id = e.company_id
   JOIN bank_accounts b ON e.person_id = b.person_id
   GROUP BY c.id
   ORDER BY avg_salary DESC
   LIMIT 10;
   ```

---

### 📐 Comparativa: MongoDB vs Supabase

| Aspecto | MongoDB (Data Lake) | Supabase (Data Warehouse) |
|---------|---------------------|---------------------------|
| **Estructura** | 1 documento JSON | 5 tablas relacionadas |
| **Duplicados** | Empresas repetidas 18x | Empresas únicas (3,000) |
| **Búsqueda** | Simple (1 colección) | Compleja (JOINs múltiples) |
| **Actualización** | Difícil (muchos docs) | Fácil (1 registro) |
| **Integridad** | Manual (validación app) | Automática (constraints DB) |
| **Escalabilidad** | Horizontal (sharding) | Vertical + read replicas |
| **Uso ideal** | Ingesta rápida, schema flexible | Análisis, reportes, BI |

---

## 🎯 Casos de Uso Prácticos

### 1. **Análisis Salarial por Ciudad**

```sql
-- Query en Supabase
SELECT 
  l.city,
  COUNT(*) as total_persons,
  AVG(b.salary) as avg_salary,
  MIN(b.salary) as min_salary,
  MAX(b.salary) as max_salary
FROM locations l
JOIN bank_accounts b ON l.person_id = b.person_id
GROUP BY l.city
HAVING COUNT(*) >= 10
ORDER BY avg_salary DESC;
```

**Resultado (ejemplo)**:
```
city        | total_persons | avg_salary | min_salary | max_salary
------------|---------------|------------|------------|------------
Madrid      | 1,234         | 72,000     | 25,000     | 145,000
Barcelona   | 987           | 68,000     | 22,000     | 138,000
Valencia    | 654           | 62,000     | 20,000     | 120,000
```

**Aplicación**: Dashboard para visualizar costos de vida y salarios por región.

---

### 2. **Top Empresas por Número de Empleados**

```sql
-- Query usando vista pre-construida
SELECT * FROM v_company_stats
ORDER BY total_employees DESC
LIMIT 10;
```

**Resultado**:
```
company_name        | total_employees | average_salary
--------------------|-----------------|----------------
Tech Innovations    | 18              | 72,500
Global Solutions    | 15              | 68,000
Data Analytics Corp | 12              | 85,000
```

**Aplicación**: Portal de empresas tipo Glassdoor.

---

### 3. **Distribución de Género por Empresa**

```sql
SELECT 
  c.name,
  COUNT(CASE WHEN p.sex = 'M' THEN 1 END) as male_count,
  COUNT(CASE WHEN p.sex = 'F' THEN 1 END) as female_count,
  ROUND(100.0 * COUNT(CASE WHEN p.sex = 'F' THEN 1 END) / COUNT(*), 2) as female_percentage
FROM companies c
JOIN employments e ON c.id = e.company_id
JOIN persons p ON e.person_id = p.id
GROUP BY c.id, c.name
HAVING COUNT(*) >= 10;
```

**Aplicación**: Análisis de diversidad e inclusión.

---

### 4. **Búsqueda de Personas por Múltiples Criterios**

```sql
-- Buscar "Software Engineers" en Madrid con salario > 60k
SELECT 
  p.name,
  p.last_name,
  p.email,
  e.job_title,
  c.name as company,
  b.salary
FROM persons p
JOIN locations l ON p.id = l.person_id
JOIN employments e ON p.id = e.person_id
JOIN companies c ON e.company_id = c.id
JOIN bank_accounts b ON p.id = b.person_id
WHERE l.city = 'Madrid'
  AND e.job_title ILIKE '%Software Engineer%'
  AND b.salary > 60000
  AND e.is_current = TRUE;
```

**Aplicación**: Buscador de talento para reclutadores.

---

## 💻 Ideas de Aplicaciones Frontend

### 1. 📊 **Dashboard de HR Analytics**

**Propósito**: Visualizar tendencias de empleo y salarios.

**Características**:
- KPIs: Total personas, salario promedio, ciudades
- Gráficos: Distribución salarial, top empresas
- Mapas: Heatmap de salarios por región
- Filtros: Ciudad, empresa, rango salarial

**Stack**: React + TypeScript + Recharts + Mapbox

---

### 2. 🔍 **Buscador de Talento**

**Propósito**: Encontrar personas por múltiples criterios (tipo LinkedIn).

**Características**:
- Búsqueda avanzada multi-criterio
- Perfiles detallados de personas
- Contacto directo (email, teléfono)
- Guardar búsquedas y alertas

**Stack**: Next.js + TypeScript + Tailwind + Supabase Auth

---

### 3. 🏢 **Portal de Empresas**

**Propósito**: Directorio de empresas con estadísticas.

**Características**:
- Listado de empresas con filtros
- Perfil detallado por empresa
- Lista de empleados actuales
- Estadísticas salariales

**Stack**: Vue 3 + TypeScript + Vuetify + ApexCharts

---

### 4. 💰 **Calculadora de Salarios**

**Propósito**: Comparar salarios por puesto y ubicación.

**Características**:
- Input: Puesto, ciudad, experiencia
- Output: Rango salarial, percentil
- Comparativas entre ciudades
- Top empresas que mejor pagan

**Stack**: React + Material-UI + Recharts

---

### 5. 🗺️ **Mapa Interactivo de Talento**

**Propósito**: Visualización geográfica de personas y empresas.

**Características**:
- Mapa con pins de personas/empresas
- Heatmap de salarios por región
- Clustering automático
- Filtros geográficos

**Stack**: React + Mapbox GL + PostGIS

---

## 🚀 Arquitectura Frontend Recomendada

```
┌─────────────────────────────────────────────────────────┐
│              FRONTEND (React/Next.js)                   │
│  ┌───────────────────────────────────────────────────┐ │
│  │  Components: Dashboard, Search, Map, Charts       │ │
│  └─────────────────┬─────────────────────────────────┘ │
│                    │ REST API / Real-time              │
│                    ▼                                    │
│  ┌───────────────────────────────────────────────────┐ │
│  │         SUPABASE (Backend as a Service)           │ │
│  │  ┌─────────────────────────────────────────────┐ │ │
│  │  │  PostgreSQL (Data Warehouse)                │ │ │
│  │  │  • 5 tablas relacionales                    │ │ │
│  │  │  • 26,742 registros totales                 │ │ │
│  │  └─────────────────────────────────────────────┘ │ │
│  │  ┌─────────────────────────────────────────────┐ │ │
│  │  │  REST API (Auto-generado)                   │ │ │
│  │  │  • GET /persons, /companies, /locations     │ │ │
│  │  │  • Filtros avanzados (PostgREST)            │ │ │
│  │  └─────────────────────────────────────────────┘ │ │
│  │  ┌─────────────────────────────────────────────┐ │ │
│  │  │  Auth (Email, OAuth Google/GitHub)          │ │ │
│  │  └─────────────────────────────────────────────┘ │ │
│  │  ┌─────────────────────────────────────────────┐ │ │
│  │  │  Real-time (WebSockets)                     │ │ │
│  │  │  • Actualizaciones en vivo                  │ │ │
│  │  └─────────────────────────────────────────────┘ │ │
│  └───────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### Ejemplo de API Call

```typescript
// Obtener personas con sus relaciones
const { data, error } = await supabase
  .from('persons')
  .select(`
    *,
    locations (*),
    bank_accounts (*),
    employments (
      job_title,
      companies (name, address)
    )
  `)
  .eq('locations.city', 'Madrid')
  .gte('bank_accounts.salary', 60000)
  .limit(20)
```

---

## 📚 Documentación Generada

Se han creado **4 documentos técnicos completos**:

### 1. **07_TECHNICAL_DOCUMENTATION.md**
**Contenido**:
- ✅ Explicación paso a paso del código
- ✅ Arquitectura detallada del sistema
- ✅ Flujo de datos completo (Extract, Transform, Load)
- ✅ Análisis de cada servicio (datagen, kafka, mongo, etl)
- ✅ Código comentado línea por línea

**Secciones**:
- Paso 1: Generación de datos (Python Faker)
- Paso 2: Streaming con Kafka
- Paso 3: Consumo y almacenamiento (MongoDB)
- Paso 4-7: Proceso ETL completo

---

### 2. **08_DATABASE_RELATIONSHIPS_ANALYSIS.md**
**Contenido**:
- ✅ Análisis detallado de cada tabla
- ✅ Explicación de relaciones (1:1, 1:N)
- ✅ Constraints y foreign keys
- ✅ Índices y optimizaciones
- ✅ Queries de ejemplo avanzadas
- ✅ Comparativa normalizado vs desnormalizado

**Secciones**:
- Estructura de 5 tablas con SQL completo
- Relaciones con diagramas ER
- 15 índices implementados
- 3 vistas analíticas pre-construidas
- 10+ queries de ejemplo

---

### 3. **09_FRONTEND_IDEAS.md**
**Contenido**:
- ✅ 7 ideas de aplicaciones frontend
- ✅ Mockups en ASCII
- ✅ Stack tecnológico recomendado
- ✅ Código de ejemplo (React + Supabase)
- ✅ APIs y endpoints sugeridos
- ✅ Wireframes mobile y desktop

**Aplicaciones propuestas**:
1. Dashboard de HR Analytics
2. Buscador de Talento
3. Portal de Empresas
4. Calculadora de Salarios
5. Mapa Interactivo de Talento
6. Dashboard de Tendencias
7. Red Social Profesional

---

### 4. **10_EXECUTIVE_SUMMARY.md** (este documento)
**Contenido**:
- ✅ Resumen ejecutivo del proyecto
- ✅ Consolidación de todos los análisis
- ✅ Casos de uso prácticos
- ✅ Recomendaciones finales

---

## 🎓 Conclusiones y Recomendaciones

### ✅ Lo Que Funciona Bien

1. **Arquitectura escalable**: Kafka + MongoDB + Supabase
2. **Validación robusta**: Pydantic rechaza datos inválidos (98.1% éxito)
3. **Deduplicación automática**: Empresas y pasaportes únicos
4. **Integridad referencial**: Foreign Keys + CASCADE
5. **Performance optimizado**: 15 índices en Supabase

---

### ⚠️ Áreas de Mejora

1. **Velocidad de procesamiento**
   - Actual: 0.5 docs/segundo
   - Mejora: Usar `asyncio` para paralelizar
   - Objetivo: 5-10 docs/segundo

2. **Historial laboral**
   - Actual: Solo empleo actual (`is_current = TRUE`)
   - Mejora: Permitir múltiples empleos por persona
   - Beneficio: Análisis de movilidad laboral

3. **Datos inconsistentes**
   - Actual: 112 documentos rechazados (1.9%)
   - Mejora: Implementar corrección automática
   - Beneficio: Aprovechar más datos

4. **Tabla desnormalizada**
   - Actual: 5 tablas (4-5 JOINs por query)
   - Mejora: Crear tabla única para OLAP
   - Beneficio: Queries 10x más rápidas

---

### 🚀 Roadmap Futuro

#### Fase 1: Optimización Backend (1-2 semanas)
- [ ] Implementar procesamiento asíncrono (asyncio)
- [ ] Crear tabla desnormalizada (`person_data`)
- [ ] Agregar índices parciales para queries frecuentes
- [ ] Implementar caché con Redis

#### Fase 2: Frontend MVP (2-3 semanas)
- [ ] Setup Next.js + TypeScript + Supabase
- [ ] Dashboard principal con KPIs
- [ ] Listado de personas con búsqueda
- [ ] Perfil detallado de persona
- [ ] Deploy en Vercel

#### Fase 3: Funcionalidades Avanzadas (4-6 semanas)
- [ ] Mapa interactivo con Mapbox
- [ ] Gráficos avanzados (D3.js)
- [ ] Autenticación (Supabase Auth)
- [ ] Calculadora de salarios
- [ ] Exportación de reportes (PDF)

#### Fase 4: Escalabilidad (continuo)
- [ ] Particionamiento de tablas grandes
- [ ] Monitoreo con Prometheus + Grafana
- [ ] CI/CD con GitHub Actions
- [ ] Tests automatizados (Pytest + Jest)

---

## 📞 Próximos Pasos Recomendados

### Para Análisis de Datos:

1. **Explorar datos en Supabase**
   ```sql
   -- Ver tabla de resumen
   SELECT * FROM v_persons_current_job LIMIT 10;
   
   -- Estadísticas por empresa
   SELECT * FROM v_company_stats ORDER BY total_employees DESC;
   ```

2. **Crear visualizaciones en Tableau/Power BI**
   - Conectar a Supabase PostgreSQL
   - Importar vistas pre-construidas
   - Crear dashboards interactivos

3. **Exportar datos para ML**
   ```python
   # Exportar a CSV para análisis
   import pandas as pd
   df = pd.read_sql("SELECT * FROM v_persons_current_job", supabase_conn)
   df.to_csv("persons_data.csv", index=False)
   ```

---

### Para Desarrollo Frontend:

1. **Setup inicial**
   ```bash
   npx create-next-app@latest p-factoria-frontend --typescript
   cd p-factoria-frontend
   npm install @supabase/supabase-js recharts
   ```

2. **Configurar Supabase**
   ```typescript
   // lib/supabase.ts
   import { createClient } from '@supabase/supabase-js'
   
   export const supabase = createClient(
     process.env.NEXT_PUBLIC_SUPABASE_URL!,
     process.env.NEXT_PUBLIC_SUPABASE_KEY!
   )
   ```

3. **Crear primer componente**
   ```typescript
   // Listar personas
   const { data } = await supabase
     .from('persons')
     .select('*, locations(*), bank_accounts(*)')
     .limit(10)
   ```

---

### Para Presentación Técnica:

1. **Diapositivas clave**:
   - Slide 1: Arquitectura del sistema
   - Slide 2: Flujo de datos (Extract, Transform, Load)
   - Slide 3: Modelo relacional (5 tablas)
   - Slide 4: Estadísticas de procesamiento
   - Slide 5: Casos de uso y aplicaciones frontend

2. **Demo en vivo**:
   - Ejecutar query en Supabase
   - Mostrar dashboard (si está desarrollado)
   - Explicar relaciones entre tablas

3. **Preguntas frecuentes**:
   - ¿Por qué no una tabla única? → Normalización evita redundancia
   - ¿Por qué MongoDB + Supabase? → Data Lake (flexible) + Data Warehouse (estructurado)
   - ¿Cómo escala? → Kafka para streaming, Supabase para análisis

---

## 📊 Métricas Finales

```
┌────────────────────────────────────────────────────────┐
│           PROYECTO P-FACTORIA - FINALIZADO            │
├────────────────────────────────────────────────────────┤
│                                                         │
│  📦 Servicios Implementados:         5                 │
│     ├─ random_generator                                │
│     ├─ kafka + zookeeper                               │
│     ├─ mongo_consumer                                  │
│     └─ etl_service                                     │
│                                                         │
│  📊 Datos Procesados:                6,026 docs        │
│  ✅ Tasa de éxito:                   98.1%             │
│  🏢 Empresas únicas:                 ~3,000            │
│  📝 Registros en Supabase:           26,742            │
│  🔗 Relaciones implementadas:        4                 │
│  📈 Índices creados:                 15                │
│  📚 Documentos técnicos:             4                 │
│                                                         │
│  ⏱️  Tiempo de procesamiento:        3.3 horas        │
│  ⚡ Velocidad:                       0.50 docs/seg     │
│                                                         │
│  💻 Líneas de código:                ~1,500            │
│  🐳 Servicios Docker:                5                 │
│  📄 Archivos de configuración:       8                 │
│                                                         │
└────────────────────────────────────────────────────────┘
```

---

## 🎉 Conclusión Final

El proyecto **P-FACTORIA** demuestra exitosamente cómo implementar un pipeline de datos moderno que:

1. ✅ **Genera datos realistas** con Python Faker
2. ✅ **Procesa streaming en tiempo real** con Kafka
3. ✅ **Almacena datos crudos** en MongoDB Atlas (Data Lake)
4. ✅ **Valida y transforma** con Pydantic (ETL)
5. ✅ **Estructura datos relacionales** en Supabase (Data Warehouse)
6. ✅ **Habilita análisis avanzados** con SQL y vistas

**Resultado**: Sistema listo para ser consumido por aplicaciones frontend o herramientas de BI.

---

**Documentos Relacionados**:
- 📖 [07_TECHNICAL_DOCUMENTATION.md](./07_TECHNICAL_DOCUMENTATION.md) - Explicación técnica completa
- 📖 [08_DATABASE_RELATIONSHIPS_ANALYSIS.md](./08_DATABASE_RELATIONSHIPS_ANALYSIS.md) - Análisis de relaciones
- 📖 [09_FRONTEND_IDEAS.md](./09_FRONTEND_IDEAS.md) - Ideas de aplicaciones frontend

---

**Proyecto**: P-FACTORIA  
**Fecha**: 18 de noviembre de 2025  
**Versión**: 1.0  
**Estado**: ✅ PRODUCCIÓN
