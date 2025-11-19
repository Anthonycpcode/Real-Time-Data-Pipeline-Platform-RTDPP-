# 🏭 P-FACTORIA Dashboard - Frontend Streamlit

Dashboard interactivo para visualizar y analizar datos del Data Warehouse de P-FACTORIA (Supabase).

## 🎯 Características

### **Páginas y Casos de Uso**

#### 1. **📊 Dashboard General**
- Métricas principales (personas, empresas, empleos, cuentas bancarias)
- Salario promedio
- Top 10 ciudades con más personas
- Top 10 empresas con más empleados
- Distribución por género

#### 2. **👤 Búsqueda de Personas**
- Búsqueda avanzada por nombre, email o pasaporte
- Información personal completa
- Ubicación y datos de contacto
- Información laboral (empresa, puesto)
- Datos bancarios (IBAN, salario)
- Vista previa de últimas 100 personas

#### 3. **🏢 Análisis de Empresas**
- Total de empresas y empleados
- Búsqueda de empresas por nombre
- Filtro por número mínimo de empleados
- Top 20 empresas visualizado en gráfico de barras
- Tabla completa de empresas

#### 4. **💰 Análisis Salarial**
- Salario promedio, mediano, máximo y mínimo
- Filtros por rango salarial
- Histograma de distribución de salarios
- Box plot para detectar outliers
- Top 20 salarios más altos

#### 5. **🌍 Distribución Geográfica**
- Total de ciudades
- Ciudad con más personas
- Filtro por mínimo de personas
- Top 20 ciudades en gráfico de barras
- Gráfico de pastel (top 10)
- Treemap de ciudades
- Tabla completa

#### 6. **📈 Análisis de Empleos**
- Total de empleos y empleos activos
- Títulos de trabajo únicos
- Top 20 puestos más comunes
- Top 10 empresas por empleados
- Estado de empleos (activo/inactivo)
- Últimos 100 empleos

#### 7. **🔍 Explorador de Datos**
- Consulta directa a cualquier tabla
- Selector de tabla (persons, companies, locations, employments, bank_accounts)
- Límite configurable de registros
- Información de columnas (tipo, nulos)
- Descarga en formato CSV

---

## 🚀 Instalación Local

### **Requisitos**
- Python 3.9+
- Acceso a Supabase con credenciales
- Archivo `.env` configurado en la raíz del proyecto

### **Paso 1: Instalar dependencias**

```bash
cd frontend
pip install -r requirements.txt
```

### **Paso 2: Verificar configuración**

El frontend usa el archivo `.env` de la raíz del proyecto (`P-FACTORIA/.env`).

Asegúrate de que contenga:
```env
SUPABASE_URL=https://tu-proyecto.supabase.co
SUPABASE_KEY=tu-anon-key-aqui
```

**Nota:** No necesitas crear un `.env` en el directorio `frontend/`, se usa el del proyecto principal.

### **Paso 3: Ejecutar la aplicación**

```bash
# Opción A: Script automatizado
./start.sh

# Opción B: Manual
streamlit run app.py
```

La aplicación estará disponible en: `http://localhost:8501`

---

## 🌐 Despliegue en Render

### **Opción 1: Despliegue Automático (Recomendado)**

1. **Crear cuenta en Render**: https://render.com
2. **Conectar repositorio de GitHub**
3. **Crear nuevo Web Service**
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true`
4. **Configurar variables de entorno** en Render Dashboard:
   - `SUPABASE_URL`: Tu URL de Supabase
   - `SUPABASE_KEY`: Tu clave anónima de Supabase

### **Opción 2: Despliegue con render.yaml**

El archivo `render.yaml` ya está configurado. Simplemente:

1. Haz push del código a GitHub
2. Conecta el repositorio en Render
3. Render detectará automáticamente `render.yaml`
4. Configura las variables de entorno en el dashboard

### **Variables de Entorno en Render**

En el dashboard de Render, agrega:

| Variable | Valor |
|----------|-------|
| `SUPABASE_URL` | `https://tu-proyecto.supabase.co` |
| `SUPABASE_KEY` | `tu-anon-key` |

---

## 🎨 Características Técnicas

### **Optimizaciones Implementadas**

#### 1. **Caché Inteligente** ✅
- `@st.cache_resource`: Conexión Supabase (singleton)
- `@st.cache_data(ttl=300)`: Datos consultados (5 minutos)
- Reduce carga en la base de datos
- Mejora velocidad de respuesta

#### 2. **Consultas Eficientes** ✅
- Select específico de columnas necesarias
- Límites configurables
- Joins optimizados con `.select('*, table(columns)')`
- Uso de índices de Supabase

#### 3. **UI Responsiva** ✅
- Layout wide para mejor aprovechamiento del espacio
- Columnas adaptativas
- Gráficos interactivos con Plotly
- Spinners de carga
- Mensajes de estado (success, warning, error)

#### 4. **Manejo de Errores** ✅
- Validación de variables de entorno
- Manejo de datos vacíos
- Conversión de tipos segura
- Mensajes informativos al usuario

#### 5. **Exportación de Datos** ✅
- Descarga directa en formato CSV
- Nombres de archivo con timestamp
- Encoding UTF-8

---

## 📊 Estructura del Proyecto

```
frontend/
├── app.py                    # Aplicación principal Streamlit
├── requirements.txt          # Dependencias Python
├── render.yaml              # Configuración para Render
├── .env.example             # Plantilla de variables de entorno
├── .streamlit/
│   └── config.toml          # Configuración de Streamlit (tema, servidor)
└── README.md                # Esta documentación
```

---

## 🔧 Configuración Avanzada

### **Modificar Tema**

Edita `.streamlit/config.toml`:

```toml
[theme]
primaryColor = "#667eea"      # Color primario (botones, links)
backgroundColor = "#ffffff"    # Fondo principal
secondaryBackgroundColor = "#f0f2f6"  # Fondo secundario
textColor = "#1f2937"         # Color del texto
```

### **Ajustar Caché**

En `app.py`, modifica el TTL (Time To Live):

```python
@st.cache_data(ttl=300)  # 300 segundos = 5 minutos
```

### **Cambiar Límites de Datos**

Modifica los límites en las funciones:

```python
def get_persons_data(supabase: Client, limit: int = 1000):
    # Cambiar 1000 por el límite deseado
```

---

## 📱 Casos de Uso

### **Caso 1: Búsqueda de Empleado**
**Usuario**: Recursos Humanos  
**Necesidad**: Buscar información completa de un empleado  
**Solución**: Página "Búsqueda de Personas" → buscar por nombre/email → ver perfil completo

### **Caso 2: Análisis de Compensación**
**Usuario**: Director Financiero  
**Necesidad**: Analizar distribución salarial  
**Solución**: Página "Análisis Salarial" → ver métricas + histograma → identificar outliers

### **Caso 3: Expansión Geográfica**
**Usuario**: Gerente de Expansión  
**Necesidad**: Identificar ciudades con más presencia  
**Solución**: Página "Distribución Geográfica" → ver top ciudades → planificar apertura de oficinas

### **Caso 4: Benchmarking de Empresas**
**Usuario**: Analista de Mercado  
**Necesidad**: Comparar número de empleados entre empresas  
**Solución**: Página "Análisis de Empresas" → filtrar por empleados → comparar

### **Caso 5: Auditoría de Datos**
**Usuario**: Data Steward  
**Necesidad**: Revisar calidad de datos crudos  
**Solución**: Página "Explorador de Datos" → seleccionar tabla → ver info de columnas → detectar nulos

### **Caso 6: Reporte Ejecutivo**
**Usuario**: CEO  
**Necesidad**: Vista general de métricas clave  
**Solución**: Página "Dashboard General" → ver todas las métricas en un solo lugar

### **Caso 7: Análisis de Talento**
**Usuario**: Headhunter  
**Necesidad**: Identificar puestos más comunes  
**Solución**: Página "Análisis de Empleos" → ver top 20 puestos → detectar tendencias

---

## 🛠️ Troubleshooting

### **Error: "SUPABASE_URL not found"**
**Solución**: Asegúrate de configurar las variables de entorno en `.env` o en Render.

### **Error: "Unable to connect to Supabase"**
**Solución**: Verifica que las credenciales sean correctas y que el proyecto de Supabase esté activo.

### **Datos no se actualizan**
**Solución**: Usa el botón "🔄 Refrescar datos" en el sidebar para limpiar el caché.

### **Aplicación lenta**
**Solución**: 
- Reduce los límites de registros en las funciones
- Aumenta el TTL del caché si los datos no cambian frecuentemente
- Verifica que los índices de Supabase estén creados

### **Gráficos no se muestran**
**Solución**: Verifica que Plotly esté instalado correctamente: `pip install plotly==5.18.0`

---

## 📈 Rendimiento

### **Benchmarks** (con 6,026 registros)

| Operación | Tiempo | Notas |
|-----------|--------|-------|
| Carga inicial | ~2-3s | Primera vez (sin caché) |
| Navegación entre páginas | ~0.5s | Con caché activo |
| Búsqueda de persona | ~1-2s | Consulta con joins |
| Generación de gráficos | ~0.5-1s | Plotly optimizado |
| Exportación CSV | ~0.5s | Hasta 1000 registros |

### **Optimizaciones Aplicadas**

✅ **Cache de conexión Supabase** (singleton)  
✅ **Cache de consultas** (TTL 5 min)  
✅ **Límites configurables** (evita overload)  
✅ **Lazy loading** (solo se cargan datos visibles)  
✅ **Joins optimizados** (select específico)

---

## 🔐 Seguridad

### **Mejores Prácticas Implementadas**

✅ **Variables de entorno** para credenciales  
✅ **Uso de Anon Key** (no Service Key)  
✅ **CORS deshabilitado** en producción  
✅ **XSRF Protection** habilitado  
✅ **No se exponen credenciales** en código

### **Configuración de Supabase**

Asegúrate de tener RLS (Row Level Security) configurado en Supabase si es necesario:

```sql
-- Ejemplo: Permitir lectura pública
ALTER TABLE persons ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Permitir lectura pública"
ON persons FOR SELECT
USING (true);
```

---

## 🚀 Mejoras Futuras

- [ ] Autenticación de usuarios
- [ ] Exportación a Excel con múltiples hojas
- [ ] Gráficos de series temporales
- [ ] Filtros avanzados con rango de fechas
- [ ] Mapas interactivos con geolocalización
- [ ] Notificaciones en tiempo real
- [ ] Comparación de métricas año a año
- [ ] Dashboard personalizable por usuario

---

## 📞 Soporte

Para preguntas o problemas:
1. Revisa la documentación del proyecto principal: [README.md](../01_README.md)
2. Consulta la guía de configuración de Supabase: [03_SETUP.md](../03_SETUP.md)
3. Revisa las preguntas técnicas: [08_QA_PRESENTATION.md](../08_QA_PRESENTATION.md)

---

## 📝 Licencia

Este proyecto forma parte de P-FACTORIA y sigue la misma licencia del proyecto principal.

---

**Desarrollado con ❤️ usando Streamlit + Supabase**
