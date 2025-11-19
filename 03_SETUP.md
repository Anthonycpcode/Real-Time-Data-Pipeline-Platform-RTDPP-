# 📋 Guía Rápida: Configuración de Supabase

## 🎯 Objetivo
Configurar Supabase como **Data Warehouse** para recibir datos limpios desde MongoDB Atlas.

---

## ✅ Paso 1: Crear Proyecto en Supabase

1. Ve a [https://supabase.com](https://supabase.com)
2. Clic en **"Start your project"** o **"New Project"**
3. Llena los datos:
   - **Name**: `P-FACTORIA-DW` (o el nombre que prefieras)
   - **Database Password**: Genera una segura (guárdala)
   - **Region**: Elige la más cercana
4. Clic en **"Create new project"**
5. Espera 2-3 minutos mientras se crea

---

## ✅ Paso 2: Crear el Schema (Tablas)

1. En tu proyecto de Supabase, ve a **"SQL Editor"** (icono `</>` en el menú lateral)
2. Clic en **"New query"**
3. Copia TODO el contenido del archivo `etl-service/init_supabase.sql`
4. Pega en el editor SQL
5. Clic en **"Run"** (o presiona `Cmd/Ctrl + Enter`)
6. Deberías ver: ✅ **"Success. No rows returned"**

---

## ✅ Paso 3: Obtener Credenciales

1. Ve a **"Settings"** (⚙️ en menú lateral)
2. Clic en **"API"**
3. Busca la sección **"Project API keys"**
4. Copia:
   - **URL**: `https://xxxxxxxxxxxxx.supabase.co`
   - **`anon` `public` key**: `eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`

---

## ✅ Paso 4: Configurar .env

1. Abre el archivo `.env` en la raíz del proyecto
2. Reemplaza las líneas de Supabase:

```properties
# Supabase Configuration (Data Warehouse)
SUPABASE_URL=https://xxxxxxxxxxxxx.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

3. Guarda el archivo

---

## ✅ Paso 5: Ejecutar ETL

### Opción A: Script (Recomendado)
```bash
./run-etl.sh
```

### Opción B: Docker
```bash
docker compose up etl_service
```

---

## 🎉 ¡Listo!

Ahora el ETL extraerá datos de MongoDB Atlas, los validará y los cargará en Supabase.

### Verificar Datos en Supabase

1. Ve a **"Table Editor"** en Supabase
2. Deberías ver las tablas:
   - `persons`
   - `locations`
   - `companies`
   - `employments`
   - `bank_accounts`

3. Clic en cualquier tabla para ver los datos

### Consultas de Ejemplo

```sql
-- Ver personas con su ubicación actual
SELECT * FROM v_persons_current_job LIMIT 10;

-- Empresas con más empleados
SELECT * FROM v_company_stats ORDER BY employee_count DESC;

-- Distribución por país
SELECT * FROM v_geographic_distribution;
```

---

## 🔧 Troubleshooting

### ❌ "Invalid API key"
→ Verifica que copiaste la **`anon public`** key (no la `service_role`)

### ❌ "relation does not exist"
→ Asegúrate de ejecutar `init_supabase.sql` completo

### ❌ "Unable to connect to Supabase"
→ Verifica que la URL sea correcta (incluye `https://`)

---

## 📚 Recursos

- 📖 [Documentación de Supabase](https://supabase.com/docs)
- 🎥 [Video tutorial](https://www.youtube.com/watch?v=zBZgdTb-dns)
- 💬 [Discord de Supabase](https://discord.supabase.com)
