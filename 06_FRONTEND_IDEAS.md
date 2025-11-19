# 🚀 Ideas de Aplicaciones Frontend para P-FACTORIA

## 📋 Índice

1. [Resumen de Datos Disponibles](#resumen-de-datos-disponibles)
2. [Ideas de Aplicaciones Frontend](#ideas-de-aplicaciones-frontend)
3. [Arquitectura Frontend Recomendada](#arquitectura-frontend-recomendada)
4. [APIs y Endpoints Sugeridos](#apis-y-endpoints-sugeridos)
5. [Mockups y Wireframes](#mockups-y-wireframes)
6. [Stack Tecnológico Recomendado](#stack-tecnológico-recomendado)

---

## 📊 Resumen de Datos Disponibles

### Datos Estructurados en Supabase

```
📦 5,914 Personas con:
├─ 👤 Datos Personales (nombre, email, teléfono, pasaporte)
├─ 📍 Ubicación (ciudad, dirección, IP)
├─ 💼 Empleo Actual (puesto, empresa)
├─ 🏢 Empresa (nombre, dirección, contacto)
└─ 💰 Datos Bancarios (IBAN, salario, moneda)

📊 ~3,000 Empresas Únicas con:
├─ Nombre y contacto
├─ Dirección física
└─ Lista de empleados
```

### Capacidades Analíticas

- ✅ Búsqueda y filtrado de personas
- ✅ Análisis salarial por ciudad/empresa
- ✅ Distribución geográfica
- ✅ Estadísticas de empresas
- ✅ Reportes personalizados

---

## 💡 Ideas de Aplicaciones Frontend

### 1. 📊 **Dashboard de Análisis de Recursos Humanos (HR Analytics)**

**Descripción**: Panel de control para analizar tendencias de empleo, salarios y distribución de talento.

#### Características Principales

**Vista 1: Resumen Ejecutivo**
```
┌─────────────────────────────────────────────────────────────┐
│  📊 HR Analytics Dashboard                    [Filtros ▼]   │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ 5,914    │  │ 3,000+   │  │ €60,000  │  │ 45 cities│   │
│  │ Personas │  │ Empresas │  │ Salario  │  │ Cobertura│   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
│                                                               │
│  📈 Distribución Salarial por Ciudad                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │              📊 Gráfico de Barras                    │   │
│  │   Madrid    ████████████████░░░░░░░░  €72,000      │   │
│  │   Barcelona ███████████████░░░░░░░░░  €68,000      │   │
│  │   Valencia  ██████████████░░░░░░░░░░  €62,000      │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                               │
│  🏢 Top 10 Empresas por Empleados                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  1. Tech Innovations       18 empleados  €72,500    │   │
│  │  2. Global Solutions       15 empleados  €68,000    │   │
│  │  3. Data Analytics Corp    12 empleados  €85,000    │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

#### Vistas Adicionales

1. **Vista Geográfica (Mapa)**
   - Mapa interactivo con pins de ubicación
   - Heatmap de salarios por región
   - Filtros por ciudad/país

2. **Vista de Empresas**
   - Lista de empresas con estadísticas
   - Gráfico de empleados por empresa
   - Análisis de diversidad (género)

3. **Vista de Salarios**
   - Distribución salarial (histograma)
   - Comparativas por sector
   - Análisis de brechas salariales

#### Stack Sugerido
```
Frontend: React + TypeScript + Recharts/D3.js
Backend: Supabase (REST API + Real-time)
Maps: Mapbox GL / Leaflet
Charts: Recharts / Chart.js / D3.js
```

---

### 2. 🔍 **Buscador Avanzado de Personas (People Search Engine)**

**Descripción**: Motor de búsqueda tipo LinkedIn para encontrar personas por múltiples criterios.

#### Características Principales

**Interfaz de Búsqueda**
```
┌───────────────────────────────────────────────────────────────┐
│  🔍 People Search                                   [Login]   │
├───────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │  🔎 Buscar por nombre, empresa, ciudad...              │  │
│  └─────────────────────────────────────────────────────────┘  │
│                                                                 │
│  Filtros Avanzados:                                            │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐            │
│  │ Ciudad  │ │ Empresa │ │ Salario │ │ Puesto  │            │
│  │   ▼     │ │   ▼     │ │   ▼     │ │   ▼     │            │
│  └─────────┘ └─────────┘ └─────────┘ └─────────┘            │
│                                                                 │
│  Resultados (1,234):                                           │
│  ┌─────────────────────────────────────────────────────────┐  │
│  │ 👤 John Doe                            [Ver Perfil]     │  │
│  │    Software Engineer @ Tech Corp                        │  │
│  │    📍 Madrid, Spain  │  💰 €50,000  │  📧 john@...     │  │
│  ├─────────────────────────────────────────────────────────┤  │
│  │ 👤 Jane Smith                          [Ver Perfil]     │  │
│  │    Data Analyst @ Global Solutions                      │  │
│  │    📍 Barcelona      │  💰 €60,000  │  📧 jane@...     │  │
│  └─────────────────────────────────────────────────────────┘  │
└───────────────────────────────────────────────────────────────┘
```

#### Funcionalidades

1. **Búsqueda Multi-criterio**
   - Por nombre, email, pasaporte
   - Por empresa, puesto de trabajo
   - Por ciudad, rango salarial

2. **Filtros Avanzados**
   - Rango salarial (slider)
   - Ubicación geográfica
   - Tipo de empresa
   - Género

3. **Perfil Detallado**
   - Información completa de la persona
   - Historial laboral (futuro)
   - Contactos (email, teléfono)
   - Ubicación en mapa

#### Stack Sugerido
```
Frontend: Next.js + TypeScript + Tailwind CSS
Search: Supabase Full-Text Search / Algolia
Backend: Supabase (REST API)
State: Zustand / Redux Toolkit
```

---

### 3. 🏢 **Portal de Empresas (Company Directory)**

**Descripción**: Directorio de empresas con perfiles detallados y estadísticas.

#### Características Principales

**Vista Principal**
```
┌──────────────────────────────────────────────────────────────┐
│  🏢 Company Directory                          [Search 🔍]   │
├──────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  🏢 Tech Innovations                      [Follow ⭐]   │  │
│  │  ─────────────────────────────────────────────────────  │  │
│  │  📍 Business Street 456, Madrid                         │  │
│  │  📧 info@techinnovations.com  │  📞 +34 912 345 678    │  │
│  │                                                          │  │
│  │  👥 18 empleados  │  💰 Promedio: €72,500              │  │
│  │                                                          │  │
│  │  Distribución de Puestos:                               │  │
│  │  ▓▓▓▓▓▓▓▓░░ Software Engineers (8)                     │  │
│  │  ▓▓▓▓▓░░░░░ Data Analysts (5)                          │  │
│  │  ▓▓▓░░░░░░░ Product Managers (3)                       │  │
│  │                                                          │  │
│  │  [Ver Empleados]  [Estadísticas]  [Contacto]           │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                                │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  🏢 Global Solutions                     [Follow ⭐]    │  │
│  │  ...                                                     │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

#### Funcionalidades

1. **Listado de Empresas**
   - Grid/lista con tarjetas
   - Ordenar por: empleados, salario promedio
   - Filtrar por: ciudad, sector

2. **Perfil de Empresa**
   - Información de contacto
   - Lista de empleados actuales
   - Estadísticas salariales
   - Gráficos de distribución

3. **Comparador de Empresas**
   - Seleccionar 2-3 empresas
   - Comparar salarios, empleados, ubicación

#### Stack Sugerido
```
Frontend: Vue 3 + TypeScript + Vuetify
Backend: Supabase (REST API)
Charts: ApexCharts / ECharts
```

---

### 4. 💰 **Calculadora de Salarios (Salary Insights)**

**Descripción**: Herramienta para analizar y comparar salarios por puesto/ubicación.

#### Características Principales

**Interfaz**
```
┌──────────────────────────────────────────────────────────────┐
│  💰 Salary Insights                                          │
├──────────────────────────────────────────────────────────────┤
│                                                                │
│  ¿Cuánto deberías ganar?                                      │
│  ┌──────────────────────────────────────────────────────┐    │
│  │  Puesto:  [Software Engineer      ▼]                 │    │
│  │  Ciudad:  [Madrid                 ▼]                 │    │
│  │  Experiencia: [● ● ● ○ ○] 3 años                     │    │
│  └──────────────────────────────────────────────────────┘    │
│                                                                │
│  📊 Resultados:                                               │
│  ┌──────────────────────────────────────────────────────┐    │
│  │  Salario Promedio:   €65,000 / año                   │    │
│  │  Rango:              €45,000 - €95,000               │    │
│  │  Tu posición:        ─────●────────                  │    │
│  │                      (Percentil 60)                   │    │
│  │                                                        │    │
│  │  📈 Distribución:                                     │    │
│  │  ┌─────────────────────────────────────────────┐     │    │
│  │  │         ▁▃▅▇█▇▅▃▁                           │     │    │
│  │  │  €40k  €50k  €60k  €70k  €80k  €90k        │     │    │
│  │  └─────────────────────────────────────────────┘     │    │
│  │                                                        │    │
│  │  🏆 Top 5 Empresas que mejor pagan:                  │    │
│  │  1. Data Analytics Corp  - €85,000                   │    │
│  │  2. Tech Innovations     - €72,500                   │    │
│  │  3. Global Solutions     - €68,000                   │    │
│  └──────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────┘
```

#### Funcionalidades

1. **Calculadora Interactiva**
   - Inputs: puesto, ciudad, experiencia
   - Output: rango salarial, percentil

2. **Comparativas**
   - Por ciudad (Madrid vs Barcelona)
   - Por empresa (Tech Corp vs otros)
   - Por género (análisis de brecha)

3. **Reportes**
   - Descargar PDF con análisis
   - Compartir en redes sociales
   - Guardar búsquedas

#### Stack Sugerido
```
Frontend: React + TypeScript + Material-UI
Charts: Recharts / Victory
Backend: Supabase + PostgreSQL Functions
```

---

### 5. 🗺️ **Mapa Interactivo de Talento (Talent Map)**

**Descripción**: Mapa geográfico con visualización de personas y empresas.

#### Características Principales

**Interfaz**
```
┌──────────────────────────────────────────────────────────────┐
│  🗺️ Talent Map                               [Filtros ▼]     │
├──────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                     🗺️ MAPA                            │  │
│  │                                                          │  │
│  │         📍 Madrid (1,234 personas)                      │  │
│  │             └─ €72,000 promedio                         │  │
│  │             └─ 45 empresas                              │  │
│  │                                                          │  │
│  │         📍 Barcelona (987 personas)                     │  │
│  │             └─ €68,000 promedio                         │  │
│  │             └─ 38 empresas                              │  │
│  │                                                          │  │
│  │         [Heatmap de Salarios]                           │  │
│  │         🔴 Alto (>€80k)  🟡 Medio  🟢 Bajo (<€40k)     │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                                │
│  Panel Lateral:                                               │
│  ┌────────────────────────────────────────────────────────┐  │
│  │  📍 Madrid                                              │  │
│  │  ─────────                                              │  │
│  │  👥 1,234 personas                                      │  │
│  │  🏢 45 empresas                                         │  │
│  │  💰 €72,000 promedio                                    │  │
│  │                                                          │  │
│  │  Top Empresas:                                          │  │
│  │  • Tech Innovations (18)                                │  │
│  │  • Global Solutions (15)                                │  │
│  │  [Ver todas]                                            │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

#### Funcionalidades

1. **Mapa Interactivo**
   - Pins por persona/empresa
   - Clustering automático
   - Zoom y navegación

2. **Capas de Visualización**
   - Heatmap de salarios
   - Densidad de personas
   - Distribución de empresas

3. **Filtros Geográficos**
   - Por ciudad, región, país
   - Radio de búsqueda (km)
   - Rutas entre ciudades

#### Stack Sugerido
```
Frontend: React + TypeScript + Mapbox GL
Backend: Supabase + PostGIS
Maps: Mapbox GL / Leaflet
Clustering: Supercluster
```

---

### 6. 📈 **Dashboard de Tendencias (Trends Dashboard)**

**Descripción**: Análisis de tendencias de empleo y salarios en tiempo real.

#### Características Principales

**Vista de Tendencias**
```
┌──────────────────────────────────────────────────────────────┐
│  📈 Trends Dashboard                        [Último mes ▼]   │
├──────────────────────────────────────────────────────────────┤
│                                                                │
│  📊 Crecimiento de Empresas (últimos 6 meses)                │
│  ┌────────────────────────────────────────────────────────┐  │
│  │      │                                        ●         │  │
│  │  180 │                                   ●              │  │
│  │  160 │                           ●                      │  │
│  │  140 │                   ●                              │  │
│  │  120 │           ●                                      │  │
│  │  100 │   ●                                              │  │
│  │      └────┴────┴────┴────┴────┴────                    │  │
│  │       Ene  Feb  Mar  Abr  May  Jun                     │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                                │
│  💼 Puestos más demandados:                                   │
│  1. Software Engineer     ▓▓▓▓▓▓▓▓▓▓ 1,234 (↑ 12%)          │
│  2. Data Analyst          ▓▓▓▓▓▓▓▓░░   987 (↑ 8%)           │
│  3. Product Manager       ▓▓▓▓▓▓░░░░   756 (↑ 5%)           │
│                                                                │
│  🌍 Ciudades con más crecimiento:                             │
│  1. Madrid                ▓▓▓▓▓▓▓▓▓▓ +234 personas           │
│  2. Barcelona             ▓▓▓▓▓▓▓░░░ +187 personas           │
│  3. Valencia              ▓▓▓▓▓░░░░░ +123 personas           │
└──────────────────────────────────────────────────────────────┘
```

#### Funcionalidades

1. **Análisis Temporal**
   - Crecimiento de personas/empresas
   - Evolución de salarios
   - Rotación de empleados

2. **Predicciones**
   - ML para predecir tendencias
   - Forecast de salarios
   - Demanda de puestos

3. **Alertas Personalizadas**
   - Notificaciones por email
   - Nuevas empresas en tu ciudad
   - Cambios salariales

#### Stack Sugerido
```
Frontend: React + TypeScript + Ant Design
Charts: Recharts / Nivo
Backend: Supabase + Edge Functions
ML: TensorFlow.js (predicciones)
```

---

### 7. 🤝 **Red Social Profesional (Professional Network)**

**Descripción**: Plataforma tipo LinkedIn con perfiles y conexiones.

#### Características Principales

**Perfil de Usuario**
```
┌──────────────────────────────────────────────────────────────┐
│  🤝 My Profile                              [Edit Profile]   │
├──────────────────────────────────────────────────────────────┤
│                                                                │
│  ┌──────────┐  John Doe                                      │
│  │   👤     │  Software Engineer @ Tech Innovations          │
│  │          │  📍 Madrid, Spain                              │
│  └──────────┘  📧 john.doe@example.com │ 📞 +34 ...         │
│                                                                │
│  ─────────────────────────────────────────────────────────   │
│                                                                │
│  📊 Career Stats:                                             │
│  • 5 años de experiencia                                      │
│  • €50,000 actual (Percentil 60 en Madrid)                   │
│  • 2 empresas anteriores                                      │
│                                                                │
│  🏢 Empresa Actual:                                           │
│  Tech Innovations                                             │
│  • 18 colegas en la empresa                                   │
│  • €72,500 salario promedio                                  │
│  • Ver colegas →                                              │
│                                                                │
│  📍 Ubicación:                                                │
│  [Mini mapa de Madrid]                                        │
│  • 1,234 profesionales en tu ciudad                          │
│  • €72,000 salario promedio en Madrid                        │
│                                                                │
│  🎯 Recomendaciones:                                          │
│  • Conectar con colegas de Tech Innovations                  │
│  • Explorar oportunidades en Barcelona                       │
│  • Ver empresas que pagan mejor en tu sector                 │
└──────────────────────────────────────────────────────────────┘
```

#### Funcionalidades

1. **Perfiles Profesionales**
   - Información detallada
   - Historial laboral
   - Skills y competencias

2. **Conexiones**
   - Conectar con colegas
   - Ver perfiles de empresa
   - Mensajería interna

3. **Oportunidades**
   - Empresas que contratan
   - Comparativa salarial
   - Alertas de empleo

#### Stack Sugerido
```
Frontend: Next.js + TypeScript + Chakra UI
Backend: Supabase (Auth + Real-time)
Chat: Supabase Real-time
Auth: Supabase Auth (Email, OAuth)
```

---

## 🏗️ Arquitectura Frontend Recomendada

### Arquitectura General

```
┌────────────────────────────────────────────────────────────┐
│                    FRONTEND APPLICATION                    │
├────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           React / Next.js / Vue.js                   │  │
│  │           (Single Page Application)                  │  │
│  └──────────────┬───────────────────────────────────────┘  │
│                 │                                            │
│                 │ REST API / GraphQL / Real-time            │
│                 ▼                                            │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              SUPABASE (Backend)                      │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │  PostgreSQL (Data Warehouse)                   │ │  │
│  │  │  • persons, locations, companies, etc.         │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │  REST API (Auto-generado)                      │ │  │
│  │  │  GET /persons, /companies, /locations          │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │  Auth (Autenticación)                          │ │  │
│  │  │  Email, OAuth (Google, GitHub)                 │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  │  ┌────────────────────────────────────────────────┐ │  │
│  │  │  Real-time (WebSockets)                        │ │  │
│  │  │  Actualizaciones en vivo                       │ │  │
│  │  └────────────────────────────────────────────────┘ │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────┘
```

### Flujo de Datos

```
User Interaction
      ↓
React Component
      ↓
API Call (Supabase Client)
      ↓
Supabase REST API / Real-time
      ↓
PostgreSQL Query
      ↓
Response (JSON)
      ↓
State Update (Redux/Zustand)
      ↓
UI Re-render
```

---

## 🔌 APIs y Endpoints Sugeridos

### Endpoint 1: Listado de Personas

```http
GET /rest/v1/persons?select=*,locations(*),bank_accounts(*),employments(job_title,companies(*))&limit=20&offset=0
```

**Respuesta**:
```json
[
  {
    "id": 1,
    "passport": "689453660",
    "name": "John",
    "last_name": "Doe",
    "email": "john.doe@example.com",
    "locations": [{
      "city": "Madrid",
      "address": "Calle Principal 123",
      "ipv4": "192.168.1.100"
    }],
    "bank_accounts": [{
      "salary": 50000,
      "currency": "EUR"
    }],
    "employments": [{
      "job_title": "Software Engineer",
      "companies": {
        "name": "Tech Corp"
      }
    }]
  }
]
```

---

### Endpoint 2: Búsqueda Avanzada

```http
GET /rest/v1/persons?name=ilike.*John*&locations.city=eq.Madrid&bank_accounts.salary=gte.50000
```

---

### Endpoint 3: Estadísticas por Ciudad

```http
GET /rest/v1/v_geographic_distribution?order=total_persons.desc&limit=10
```

**Respuesta**:
```json
[
  {
    "city": "Madrid",
    "total_persons": 1234,
    "average_salary": 72000
  },
  {
    "city": "Barcelona",
    "total_persons": 987,
    "average_salary": 68000
  }
]
```

---

### Endpoint 4: Empresas con Empleados

```http
GET /rest/v1/companies?select=*,employments(count)&employments.is_current=eq.true
```

---

### Endpoint 5: Real-time Subscriptions

```javascript
// Suscribirse a cambios en personas
const subscription = supabase
  .channel('persons-changes')
  .on('postgres_changes', 
    { event: '*', schema: 'public', table: 'persons' },
    (payload) => {
      console.log('Change received!', payload)
    }
  )
  .subscribe()
```

---

## 🎨 Stack Tecnológico Recomendado

### Opción 1: React + TypeScript (Recomendado)

```bash
# Crear proyecto
npx create-next-app@latest p-factoria-frontend --typescript

# Instalar dependencias
cd p-factoria-frontend
npm install @supabase/supabase-js
npm install recharts           # Charts
npm install react-map-gl       # Maps
npm install @tanstack/react-table  # Tables
npm install zustand            # State management
npm install tailwindcss        # Styling
```

**Estructura del proyecto**:
```
p-factoria-frontend/
├── app/
│   ├── page.tsx               # Dashboard principal
│   ├── persons/
│   │   ├── page.tsx           # Listado de personas
│   │   └── [id]/page.tsx      # Detalle de persona
│   ├── companies/
│   │   └── page.tsx           # Listado de empresas
│   └── map/
│       └── page.tsx           # Mapa interactivo
├── components/
│   ├── PersonCard.tsx
│   ├── CompanyCard.tsx
│   ├── SalaryChart.tsx
│   └── GeographicMap.tsx
├── lib/
│   ├── supabase.ts            # Cliente Supabase
│   └── api.ts                 # API helpers
└── types/
    └── database.types.ts      # Tipos TypeScript
```

---

### Opción 2: Vue 3 + TypeScript

```bash
# Crear proyecto
npm create vue@latest p-factoria-frontend

# Instalar dependencias
cd p-factoria-frontend
npm install @supabase/supabase-js
npm install vue-chartjs chart.js
npm install vuetify
```

---

### Opción 3: Angular + TypeScript

```bash
# Crear proyecto
ng new p-factoria-frontend

# Instalar dependencias
cd p-factoria-frontend
npm install @supabase/supabase-js
npm install ngx-charts
npm install @angular/material
```

---

## 🎯 Ejemplo de Implementación: Dashboard React

### 1. Configurar Supabase Client

```typescript
// lib/supabase.ts
import { createClient } from '@supabase/supabase-js'

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL!
const supabaseKey = process.env.NEXT_PUBLIC_SUPABASE_KEY!

export const supabase = createClient(supabaseUrl, supabaseKey)
```

---

### 2. Crear Hook para Datos

```typescript
// hooks/usePersons.ts
import { useEffect, useState } from 'react'
import { supabase } from '@/lib/supabase'

interface Person {
  id: number
  name: string
  last_name: string
  email: string
  locations: { city: string; address: string }[]
  bank_accounts: { salary: number; currency: string }[]
  employments: { job_title: string; companies: { name: string } }[]
}

export function usePersons(limit = 20) {
  const [persons, setPersons] = useState<Person[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<Error | null>(null)

  useEffect(() => {
    async function fetchPersons() {
      try {
        const { data, error } = await supabase
          .from('persons')
          .select(`
            *,
            locations (*),
            bank_accounts (*),
            employments (
              job_title,
              companies (name)
            )
          `)
          .limit(limit)

        if (error) throw error
        setPersons(data || [])
      } catch (err) {
        setError(err as Error)
      } finally {
        setLoading(false)
      }
    }

    fetchPersons()
  }, [limit])

  return { persons, loading, error }
}
```

---

### 3. Componente Dashboard

```typescript
// app/page.tsx
'use client'

import { usePersons } from '@/hooks/usePersons'
import PersonCard from '@/components/PersonCard'
import StatsCard from '@/components/StatsCard'

export default function Dashboard() {
  const { persons, loading, error } = usePersons(20)

  if (loading) return <div>Cargando...</div>
  if (error) return <div>Error: {error.message}</div>

  const stats = {
    totalPersons: persons.length,
    avgSalary: persons.reduce((sum, p) => 
      sum + (p.bank_accounts[0]?.salary || 0), 0) / persons.length,
    cities: new Set(persons.map(p => p.locations[0]?.city)).size
  }

  return (
    <div className="container mx-auto p-8">
      <h1 className="text-4xl font-bold mb-8">📊 HR Analytics Dashboard</h1>
      
      {/* Stats Cards */}
      <div className="grid grid-cols-3 gap-4 mb-8">
        <StatsCard title="Total Personas" value={stats.totalPersons} />
        <StatsCard title="Salario Promedio" value={`€${stats.avgSalary.toFixed(0)}`} />
        <StatsCard title="Ciudades" value={stats.cities} />
      </div>

      {/* Persons List */}
      <div className="grid grid-cols-2 gap-4">
        {persons.map(person => (
          <PersonCard key={person.id} person={person} />
        ))}
      </div>
    </div>
  )
}
```

---

### 4. Componente PersonCard

```typescript
// components/PersonCard.tsx
interface PersonCardProps {
  person: {
    name: string
    last_name: string
    email: string
    locations: { city: string }[]
    bank_accounts: { salary: number; currency: string }[]
    employments: { job_title: string; companies: { name: string } }[]
  }
}

export default function PersonCard({ person }: PersonCardProps) {
  const location = person.locations[0]
  const salary = person.bank_accounts[0]
  const employment = person.employments[0]

  return (
    <div className="border rounded-lg p-6 shadow-md hover:shadow-lg transition">
      <h3 className="text-xl font-bold mb-2">
        👤 {person.name} {person.last_name}
      </h3>
      
      {employment && (
        <p className="text-gray-600 mb-2">
          {employment.job_title} @ {employment.companies.name}
        </p>
      )}
      
      <div className="flex gap-4 text-sm text-gray-500">
        <span>📍 {location?.city}</span>
        {salary && <span>💰 {salary.currency} {salary.salary.toLocaleString()}</span>}
      </div>
      
      <a href={`mailto:${person.email}`} className="text-blue-500 text-sm">
        📧 {person.email}
      </a>
    </div>
  )
}
```

---

## 📱 Wireframes (ASCII)

### Vista Dashboard Mobile

```
┌──────────────────────┐
│  📊 Dashboard   ☰   │
├──────────────────────┤
│                      │
│  ┌────────────────┐ │
│  │ 5,914 Personas │ │
│  └────────────────┘ │
│                      │
│  ┌────────────────┐ │
│  │ €60k Promedio  │ │
│  └────────────────┘ │
│                      │
│  📈 Gráfico         │
│  ┌────────────────┐ │
│  │ █████████      │ │
│  └────────────────┘ │
│                      │
│  Personas:          │
│  ┌────────────────┐ │
│  │ 👤 John Doe    │ │
│  │ Madrid €50k    │ │
│  └────────────────┘ │
│  ┌────────────────┐ │
│  │ 👤 Jane Smith  │ │
│  │ Barcelona €60k │ │
│  └────────────────┘ │
│                      │
│  [Ver más...]       │
└──────────────────────┘
```

---

## 🚀 Pasos para Implementar

### Paso 1: Setup Inicial

```bash
# 1. Crear proyecto Next.js
npx create-next-app@latest p-factoria-frontend --typescript

# 2. Instalar dependencias
cd p-factoria-frontend
npm install @supabase/supabase-js recharts react-map-gl zustand

# 3. Configurar variables de entorno
echo "NEXT_PUBLIC_SUPABASE_URL=https://tu-proyecto.supabase.co" > .env.local
echo "NEXT_PUBLIC_SUPABASE_KEY=tu-anon-key" >> .env.local
```

---

### Paso 2: Generar Tipos TypeScript desde Supabase

```bash
# Instalar CLI de Supabase
npm install -g supabase

# Login
supabase login

# Generar tipos
supabase gen types typescript --project-id "tu-proyecto-id" > types/database.types.ts
```

---

### Paso 3: Crear Estructura de Carpetas

```bash
mkdir -p app/{persons,companies,map,api}
mkdir -p components/{persons,companies,charts}
mkdir -p hooks
mkdir -p lib
mkdir -p types
```

---

### Paso 4: Implementar Páginas Principales

1. **Dashboard** (`app/page.tsx`)
2. **Listado de Personas** (`app/persons/page.tsx`)
3. **Detalle de Persona** (`app/persons/[id]/page.tsx`)
4. **Listado de Empresas** (`app/companies/page.tsx`)
5. **Mapa Interactivo** (`app/map/page.tsx`)

---

### Paso 5: Deploy

```bash
# Deploy en Vercel (recomendado para Next.js)
npm install -g vercel
vercel

# O deploy en Netlify
npm install -g netlify-cli
netlify deploy --prod
```

---

## 🎉 Conclusión

### Recomendaciones Finales

1. **Empezar con MVP**: Dashboard simple + listado de personas
2. **Iterar rápido**: Agregar funcionalidades gradualmente
3. **Usar Supabase al máximo**: Auth, Real-time, Storage
4. **Optimizar performance**: Paginación, lazy loading, caching

### Recursos Adicionales

- 📚 [Supabase Docs](https://supabase.com/docs)
- 📚 [Next.js Docs](https://nextjs.org/docs)
- 📚 [Recharts Docs](https://recharts.org/)
- 📚 [Mapbox GL Docs](https://docs.mapbox.com/)

---

**Documento generado el**: 18 de noviembre de 2025  
**Proyecto**: P-FACTORIA Data Warehouse  
**Versión**: 1.0
