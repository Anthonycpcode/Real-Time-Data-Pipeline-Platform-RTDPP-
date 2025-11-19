"""
P-FACTORIA Dashboard - Streamlit Frontend
Aplicación optimizada para visualizar y analizar datos del Data Warehouse (Supabase)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from supabase import create_client, Client
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import time

# Cargar dotenv para leer el .env del proyecto
from dotenv import load_dotenv

# Cargar .env desde la raíz del proyecto (un nivel arriba)
project_root = Path(__file__).parent.parent
env_path = project_root / '.env'
load_dotenv(dotenv_path=env_path)

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

st.set_page_config(
    page_title="P-FACTORIA Dashboard",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .main {
        padding: 0rem 1rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    h1, h2, h3 {
        color: #1f2937;
    }
    .dataframe {
        font-size: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# CONEXIÓN SUPABASE (CON CACHÉ)
# ============================================================================

@st.cache_resource
def init_supabase() -> Client:
    """Inicializa conexión a Supabase (singleton)"""
    url = os.environ.get("SUPABASE_URL")
    key = os.environ.get("SUPABASE_KEY")
    
    if not url or not key:
        st.error("⚠️ Configurar SUPABASE_URL y SUPABASE_KEY en variables de entorno")
        st.stop()
    
    return create_client(url, key)

# ============================================================================
# FUNCIONES DE CONSULTA (CON CACHÉ)
# ============================================================================

@st.cache_data(ttl=300)  # Cache 5 minutos
def get_statistics(supabase: Client) -> Dict:
    """Obtiene estadísticas generales del sistema"""
    stats = {}
    
    # Total personas
    persons = supabase.table('persons').select('id', count='exact').execute()
    stats['total_persons'] = persons.count
    
    # Total empresas
    companies = supabase.table('companies').select('id', count='exact').execute()
    stats['total_companies'] = companies.count
    
    # Total empleos
    employments = supabase.table('employments').select('id', count='exact').execute()
    stats['total_employments'] = employments.count
    
    # Total cuentas bancarias
    bank_accounts = supabase.table('bank_accounts').select('id', count='exact').execute()
    stats['total_bank_accounts'] = bank_accounts.count
    
    # Salario promedio
    avg_salary = supabase.table('bank_accounts').select('salary').execute()
    if avg_salary.data:
        salaries = [float(r['salary']) for r in avg_salary.data if r['salary']]
        stats['avg_salary'] = sum(salaries) / len(salaries) if salaries else 0
    else:
        stats['avg_salary'] = 0
    
    return stats

@st.cache_data(ttl=300)
def get_persons_data(supabase: Client, limit: int = 1000) -> pd.DataFrame:
    """Obtiene datos de personas con sus ubicaciones"""
    response = supabase.table('persons')\
        .select('*, locations(city, address, ipv4)')\
        .limit(limit)\
        .execute()
    
    if response.data:
        df = pd.DataFrame(response.data)
        # Expandir locations
        if 'locations' in df.columns:
            df['city'] = df['locations'].apply(lambda x: x[0]['city'] if x else None)
            df['address'] = df['locations'].apply(lambda x: x[0]['address'] if x else None)
            df['ipv4'] = df['locations'].apply(lambda x: x[0]['ipv4'] if x else None)
            df = df.drop('locations', axis=1)
        return df
    return pd.DataFrame()

@st.cache_data(ttl=300)
def get_employments_data(supabase: Client, limit: int = 1000) -> pd.DataFrame:
    """Obtiene datos de empleos con información de personas y empresas"""
    response = supabase.table('employments')\
        .select('*, persons(name, last_name, email), companies(name)')\
        .limit(limit)\
        .execute()
    
    if response.data:
        df = pd.DataFrame(response.data)
        # Expandir datos anidados
        if 'persons' in df.columns:
            df['person_name'] = df['persons'].apply(lambda x: f"{x['name']} {x['last_name']}" if x else None)
            df['person_email'] = df['persons'].apply(lambda x: x['email'] if x else None)
            df = df.drop('persons', axis=1)
        if 'companies' in df.columns:
            df['company_name'] = df['companies'].apply(lambda x: x['name'] if x else None)
            df = df.drop('companies', axis=1)
        return df
    return pd.DataFrame()

@st.cache_data(ttl=300)
def get_salaries_data(supabase: Client, limit: int = 1000) -> pd.DataFrame:
    """Obtiene datos de salarios con información de personas"""
    response = supabase.table('bank_accounts')\
        .select('*, persons(name, last_name, email)')\
        .limit(limit)\
        .execute()
    
    if response.data:
        df = pd.DataFrame(response.data)
        if 'persons' in df.columns:
            df['person_name'] = df['persons'].apply(lambda x: f"{x['name']} {x['last_name']}" if x else None)
            df['person_email'] = df['persons'].apply(lambda x: x['email'] if x else None)
            df = df.drop('persons', axis=1)
        return df
    return pd.DataFrame()

@st.cache_data(ttl=300)
def get_companies_stats(supabase: Client) -> pd.DataFrame:
    """Obtiene estadísticas por empresa"""
    response = supabase.table('companies')\
        .select('id, name')\
        .execute()
    
    if not response.data:
        return pd.DataFrame()
    
    companies_df = pd.DataFrame(response.data)
    
    # Obtener conteo de empleados por empresa
    emp_response = supabase.table('employments')\
        .select('company_id')\
        .execute()
    
    if emp_response.data:
        emp_df = pd.DataFrame(emp_response.data)
        emp_count = emp_df['company_id'].value_counts().reset_index()
        emp_count.columns = ['id', 'employee_count']
        companies_df = companies_df.merge(emp_count, on='id', how='left')
        companies_df['employee_count'] = companies_df['employee_count'].fillna(0).astype(int)
    else:
        companies_df['employee_count'] = 0
    
    return companies_df.sort_values('employee_count', ascending=False)

@st.cache_data(ttl=300)
def get_cities_distribution(supabase: Client) -> pd.DataFrame:
    """Obtiene distribución de personas por ciudad"""
    response = supabase.table('locations')\
        .select('city')\
        .execute()
    
    if response.data:
        df = pd.DataFrame(response.data)
        city_counts = df['city'].value_counts().reset_index()
        city_counts.columns = ['city', 'count']
        return city_counts
    return pd.DataFrame()

@st.cache_data(ttl=300)
def search_person(supabase: Client, query: str) -> pd.DataFrame:
    """Busca personas por nombre, email o pasaporte"""
    # Buscar por múltiples campos
    response = supabase.table('persons')\
        .select('*, locations(city, address), employments(job_title, companies(name)), bank_accounts(iban, salary)')\
        .or_(f'name.ilike.%{query}%,last_name.ilike.%{query}%,email.ilike.%{query}%,passport.ilike.%{query}%')\
        .execute()
    
    if response.data:
        return pd.DataFrame(response.data)
    return pd.DataFrame()

# ============================================================================
# INTERFAZ PRINCIPAL
# ============================================================================

def main():
    # Inicializar Supabase
    supabase = init_supabase()
    
    # Sidebar
    st.sidebar.image("https://via.placeholder.com/150x50/667eea/ffffff?text=P-FACTORIA", use_container_width=True)
    st.sidebar.title("🏭 P-FACTORIA")
    st.sidebar.markdown("**Data Warehouse Dashboard**")
    st.sidebar.markdown("---")
    
    # Menú de navegación
    page = st.sidebar.radio(
        "Navegación",
        [
            "📊 Dashboard General",
            "👤 Búsqueda de Personas",
            "🏢 Análisis de Empresas",
            "💰 Análisis Salarial",
            "🌍 Distribución Geográfica",
            "📈 Análisis de Empleos",
            "🔍 Explorador de Datos"
        ]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.info("**Última actualización:** " + datetime.now().strftime("%Y-%m-%d %H:%M"))
    
    # Botón de recarga
    if st.sidebar.button("🔄 Refrescar datos"):
        st.cache_data.clear()
        st.rerun()
    
    # ========================================================================
    # PÁGINA: DASHBOARD GENERAL
    # ========================================================================
    
    if page == "📊 Dashboard General":
        st.title("📊 Dashboard General")
        st.markdown("### Métricas principales del Data Warehouse")
        
        # Obtener estadísticas
        with st.spinner("Cargando estadísticas..."):
            stats = get_statistics(supabase)
        
        # Métricas en columnas
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="👥 Total Personas",
                value=f"{stats['total_persons']:,}",
                delta=None
            )
        
        with col2:
            st.metric(
                label="🏢 Total Empresas",
                value=f"{stats['total_companies']:,}",
                delta=None
            )
        
        with col3:
            st.metric(
                label="💼 Total Empleos",
                value=f"{stats['total_employments']:,}",
                delta=None
            )
        
        with col4:
            st.metric(
                label="💳 Cuentas Bancarias",
                value=f"{stats['total_bank_accounts']:,}",
                delta=None
            )
        
        st.markdown("---")
        
        # Fila 2: Salario promedio y gráficos
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### 💰 Salario Promedio")
            st.metric(
                label="Salario Promedio (EUR)",
                value=f"€{stats['avg_salary']:,.2f}",
                delta=None
            )
            
            # Gráfico de distribución de ciudades
            st.markdown("### 🌍 Top 10 Ciudades")
            cities_df = get_cities_distribution(supabase)
            if not cities_df.empty:
                fig = px.bar(
                    cities_df.head(10),
                    x='count',
                    y='city',
                    orientation='h',
                    title="Personas por Ciudad",
                    labels={'count': 'Número de Personas', 'city': 'Ciudad'}
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Gráfico de empresas con más empleados
            st.markdown("### 🏢 Top 10 Empresas por Empleados")
            companies_df = get_companies_stats(supabase)
            if not companies_df.empty:
                fig = px.bar(
                    companies_df.head(10),
                    x='employee_count',
                    y='name',
                    orientation='h',
                    title="Empresas con más Empleados",
                    labels={'employee_count': 'Número de Empleados', 'name': 'Empresa'}
                )
                fig.update_layout(height=400)
                st.plotly_chart(fig, use_container_width=True)
            
            # Distribución de género
            st.markdown("### 👥 Distribución por Género")
            persons_df = get_persons_data(supabase, limit=5000)
            if not persons_df.empty and 'sex' in persons_df.columns:
                sex_counts = persons_df['sex'].value_counts()
                fig = px.pie(
                    values=sex_counts.values,
                    names=sex_counts.index,
                    title="Distribución por Género"
                )
                st.plotly_chart(fig, use_container_width=True)
    
    # ========================================================================
    # PÁGINA: BÚSQUEDA DE PERSONAS
    # ========================================================================
    
    elif page == "👤 Búsqueda de Personas":
        st.title("👤 Búsqueda de Personas")
        st.markdown("### Busca personas por nombre, email o pasaporte")
        
        # Barra de búsqueda
        col1, col2 = st.columns([3, 1])
        with col1:
            search_query = st.text_input("🔍 Buscar", placeholder="Ejemplo: John, john@example.com, ABC123...")
        with col2:
            search_button = st.button("Buscar", use_container_width=True, type="primary")
        
        if search_query and (search_button or len(search_query) > 3):
            with st.spinner("Buscando..."):
                results = search_person(supabase, search_query)
            
            if not results.empty:
                st.success(f"✅ Se encontraron {len(results)} resultado(s)")
                
                # Mostrar resultados
                for idx, row in results.iterrows():
                    with st.expander(f"👤 {row['name']} {row['last_name']} - {row['email']}", expanded=True):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("**Información Personal**")
                            st.write(f"**Nombre:** {row['name']} {row['last_name']}")
                            st.write(f"**Email:** {row['email']}")
                            st.write(f"**Teléfono:** {row.get('phone_number', 'N/A')}")
                            st.write(f"**Pasaporte:** {row['passport']}")
                            st.write(f"**Sexo:** {row.get('sex', 'N/A')}")
                            
                            # Ubicación
                            if row.get('locations'):
                                loc = row['locations'][0] if isinstance(row['locations'], list) else row['locations']
                                st.markdown("**Ubicación**")
                                st.write(f"**Ciudad:** {loc.get('city', 'N/A')}")
                                st.write(f"**Dirección:** {loc.get('address', 'N/A')}")
                                st.write(f"**IPv4:** {loc.get('ipv4', 'N/A')}")
                        
                        with col2:
                            # Empleos
                            if row.get('employments'):
                                st.markdown("**Información Laboral**")
                                for emp in row['employments']:
                                    company_name = emp.get('companies', {}).get('name', 'N/A') if isinstance(emp.get('companies'), dict) else 'N/A'
                                    st.write(f"**Empresa:** {company_name}")
                                    st.write(f"**Puesto:** {emp.get('job_title', 'N/A')}")
                                    st.write(f"**Activo:** {'Sí' if emp.get('is_current') else 'No'}")
                            
                            # Cuenta bancaria
                            if row.get('bank_accounts'):
                                st.markdown("**Información Bancaria**")
                                for acc in row['bank_accounts']:
                                    st.write(f"**IBAN:** {acc.get('iban', 'N/A')}")
                                    st.write(f"**Salario:** €{float(acc.get('salary', 0)):,.2f}")
            else:
                st.warning("⚠️ No se encontraron resultados")
        
        # Vista previa de datos
        st.markdown("---")
        st.markdown("### 📋 Vista Previa de Personas (Últimas 100)")
        persons_df = get_persons_data(supabase, limit=100)
        if not persons_df.empty:
            display_cols = ['name', 'last_name', 'email', 'phone_number', 'passport', 'city']
            available_cols = [col for col in display_cols if col in persons_df.columns]
            st.dataframe(persons_df[available_cols], use_container_width=True, height=400)
    
    # ========================================================================
    # PÁGINA: ANÁLISIS DE EMPRESAS
    # ========================================================================
    
    elif page == "🏢 Análisis de Empresas":
        st.title("🏢 Análisis de Empresas")
        st.markdown("### Visualiza y analiza información de empresas")
        
        companies_df = get_companies_stats(supabase)
        
        if not companies_df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Total Empresas", f"{len(companies_df):,}")
            with col2:
                st.metric("Total Empleados", f"{companies_df['employee_count'].sum():,}")
            
            st.markdown("---")
            
            # Filtros
            col1, col2 = st.columns([2, 1])
            with col1:
                search_company = st.text_input("🔍 Buscar empresa", placeholder="Nombre de la empresa...")
            with col2:
                min_employees = st.number_input("Mínimo empleados", min_value=0, value=0)
            
            # Aplicar filtros
            filtered_df = companies_df.copy()
            if search_company:
                filtered_df = filtered_df[filtered_df['name'].str.contains(search_company, case=False, na=False)]
            if min_employees > 0:
                filtered_df = filtered_df[filtered_df['employee_count'] >= min_employees]
            
            st.markdown(f"### 📊 Empresas Encontradas: {len(filtered_df)}")
            
            # Gráfico de barras
            if len(filtered_df) > 0:
                fig = px.bar(
                    filtered_df.head(20),
                    x='employee_count',
                    y='name',
                    orientation='h',
                    title="Top 20 Empresas por Número de Empleados",
                    labels={'employee_count': 'Empleados', 'name': 'Empresa'},
                    color='employee_count',
                    color_continuous_scale='Viridis'
                )
                fig.update_layout(height=600)
                st.plotly_chart(fig, use_container_width=True)
                
                # Tabla de datos
                st.markdown("### 📋 Tabla de Empresas")
                st.dataframe(
                    filtered_df[['name', 'employee_count']].rename(columns={
                        'name': 'Empresa',
                        'employee_count': 'Empleados'
                    }),
                    use_container_width=True,
                    height=400
                )
    
    # ========================================================================
    # PÁGINA: ANÁLISIS SALARIAL
    # ========================================================================
    
    elif page == "💰 Análisis Salarial":
        st.title("💰 Análisis Salarial")
        st.markdown("### Visualiza y analiza la distribución de salarios")
        
        salaries_df = get_salaries_data(supabase, limit=5000)
        
        if not salaries_df.empty:
            salaries_df['salary'] = pd.to_numeric(salaries_df['salary'], errors='coerce')
            salaries_df = salaries_df.dropna(subset=['salary'])
            
            # Métricas
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Salario Promedio", f"€{salaries_df['salary'].mean():,.2f}")
            with col2:
                st.metric("Salario Mediano", f"€{salaries_df['salary'].median():,.2f}")
            with col3:
                st.metric("Salario Máximo", f"€{salaries_df['salary'].max():,.2f}")
            with col4:
                st.metric("Salario Mínimo", f"€{salaries_df['salary'].min():,.2f}")
            
            st.markdown("---")
            
            # Filtros
            col1, col2 = st.columns(2)
            with col1:
                min_salary = st.number_input("Salario Mínimo (€)", min_value=0.0, value=0.0, step=1000.0)
            with col2:
                max_salary = st.number_input("Salario Máximo (€)", min_value=0.0, value=float(salaries_df['salary'].max()), step=1000.0)
            
            # Aplicar filtro
            filtered_salaries = salaries_df[
                (salaries_df['salary'] >= min_salary) & 
                (salaries_df['salary'] <= max_salary)
            ]
            
            st.info(f"📊 Mostrando {len(filtered_salaries):,} registros")
            
            # Histograma
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.histogram(
                    filtered_salaries,
                    x='salary',
                    nbins=50,
                    title="Distribución de Salarios",
                    labels={'salary': 'Salario (€)', 'count': 'Frecuencia'}
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.box(
                    filtered_salaries,
                    y='salary',
                    title="Box Plot de Salarios",
                    labels={'salary': 'Salario (€)'}
                )
                st.plotly_chart(fig, use_container_width=True)
            
            # Tabla de salarios más altos
            st.markdown("### 💵 Top 20 Salarios Más Altos")
            top_salaries = filtered_salaries.nlargest(20, 'salary')
            if 'person_name' in top_salaries.columns:
                display_df = top_salaries[['person_name', 'person_email', 'salary', 'iban', 'currency']]
                display_df.columns = ['Nombre', 'Email', 'Salario', 'IBAN', 'Moneda']
                display_df['Salario'] = display_df['Salario'].apply(lambda x: f"€{x:,.2f}")
                st.dataframe(display_df, use_container_width=True, height=400)
    
    # ========================================================================
    # PÁGINA: DISTRIBUCIÓN GEOGRÁFICA
    # ========================================================================
    
    elif page == "🌍 Distribución Geográfica":
        st.title("🌍 Distribución Geográfica")
        st.markdown("### Visualiza la distribución de personas por ciudad")
        
        cities_df = get_cities_distribution(supabase)
        
        if not cities_df.empty:
            # Métricas
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Ciudades", f"{len(cities_df):,}")
            with col2:
                st.metric("Ciudad con más personas", cities_df.iloc[0]['city'])
            with col3:
                st.metric("Personas en top ciudad", f"{cities_df.iloc[0]['count']:,}")
            
            st.markdown("---")
            
            # Filtro
            min_persons = st.slider("Mínimo de personas por ciudad", 0, int(cities_df['count'].max()), 0)
            filtered_cities = cities_df[cities_df['count'] >= min_persons]
            
            st.info(f"📊 Mostrando {len(filtered_cities):,} ciudades")
            
            # Gráficos
            col1, col2 = st.columns(2)
            
            with col1:
                # Top 20 ciudades
                fig = px.bar(
                    filtered_cities.head(20),
                    x='count',
                    y='city',
                    orientation='h',
                    title="Top 20 Ciudades por Población",
                    labels={'count': 'Personas', 'city': 'Ciudad'},
                    color='count',
                    color_continuous_scale='Blues'
                )
                fig.update_layout(height=600)
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Gráfico de pastel (top 10)
                fig = px.pie(
                    filtered_cities.head(10),
                    values='count',
                    names='city',
                    title="Top 10 Ciudades (Distribución %)"
                )
                fig.update_layout(height=300)
                st.plotly_chart(fig, use_container_width=True)
                
                # Treemap
                fig = px.treemap(
                    filtered_cities.head(20),
                    path=['city'],
                    values='count',
                    title="Mapa de Árbol de Ciudades"
                )
                fig.update_layout(height=300)
                st.plotly_chart(fig, use_container_width=True)
            
            # Tabla completa
            st.markdown("### 📋 Tabla Completa de Ciudades")
            display_df = filtered_cities.copy()
            display_df.columns = ['Ciudad', 'Personas']
            st.dataframe(display_df, use_container_width=True, height=400)
    
    # ========================================================================
    # PÁGINA: ANÁLISIS DE EMPLEOS
    # ========================================================================
    
    elif page == "📈 Análisis de Empleos":
        st.title("📈 Análisis de Empleos")
        st.markdown("### Visualiza información sobre empleos y puestos de trabajo")
        
        employments_df = get_employments_data(supabase, limit=5000)
        
        if not employments_df.empty:
            # Métricas
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Empleos", f"{len(employments_df):,}")
            with col2:
                active_jobs = employments_df['is_current'].sum() if 'is_current' in employments_df.columns else 0
                st.metric("Empleos Activos", f"{active_jobs:,}")
            with col3:
                unique_titles = employments_df['job_title'].nunique() if 'job_title' in employments_df.columns else 0
                st.metric("Títulos Únicos", f"{unique_titles:,}")
            
            st.markdown("---")
            
            # Análisis de títulos de trabajo
            if 'job_title' in employments_df.columns:
                job_counts = employments_df['job_title'].value_counts().head(20).reset_index()
                job_counts.columns = ['job_title', 'count']
                
                col1, col2 = st.columns(2)
                
                with col1:
                    fig = px.bar(
                        job_counts,
                        x='count',
                        y='job_title',
                        orientation='h',
                        title="Top 20 Puestos de Trabajo",
                        labels={'count': 'Número de Empleados', 'job_title': 'Puesto'},
                        color='count',
                        color_continuous_scale='Greens'
                    )
                    fig.update_layout(height=600)
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    # Empleos por empresa (top 10)
                    if 'company_name' in employments_df.columns:
                        company_counts = employments_df['company_name'].value_counts().head(10).reset_index()
                        company_counts.columns = ['company', 'count']
                        
                        fig = px.pie(
                            company_counts,
                            values='count',
                            names='company',
                            title="Top 10 Empresas por Empleados"
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Estado de empleos
                    if 'is_current' in employments_df.columns:
                        status_counts = employments_df['is_current'].value_counts().reset_index()
                        status_counts.columns = ['status', 'count']
                        status_counts['status'] = status_counts['status'].map({True: 'Activo', False: 'Inactivo'})
                        
                        fig = px.pie(
                            status_counts,
                            values='count',
                            names='status',
                            title="Estado de Empleos"
                        )
                        st.plotly_chart(fig, use_container_width=True)
            
            # Tabla de empleos
            st.markdown("### 📋 Últimos 100 Empleos")
            if 'person_name' in employments_df.columns and 'company_name' in employments_df.columns:
                display_cols = ['person_name', 'person_email', 'company_name', 'job_title', 'is_current']
                available_cols = [col for col in display_cols if col in employments_df.columns]
                display_df = employments_df[available_cols].head(100)
                display_df.columns = ['Nombre', 'Email', 'Empresa', 'Puesto', 'Activo']
                if 'Activo' in display_df.columns:
                    display_df['Activo'] = display_df['Activo'].map({True: '✅', False: '❌'})
                st.dataframe(display_df, use_container_width=True, height=400)
    
    # ========================================================================
    # PÁGINA: EXPLORADOR DE DATOS
    # ========================================================================
    
    elif page == "🔍 Explorador de Datos":
        st.title("🔍 Explorador de Datos")
        st.markdown("### Consulta directa a las tablas de Supabase")
        
        # Selector de tabla
        table_name = st.selectbox(
            "Selecciona una tabla",
            ["persons", "companies", "locations", "employments", "bank_accounts"]
        )
        
        # Límite de registros
        limit = st.slider("Número de registros", 10, 1000, 100, 10)
        
        if st.button("Cargar datos", type="primary"):
            with st.spinner(f"Cargando datos de {table_name}..."):
                response = supabase.table(table_name).select('*').limit(limit).execute()
                
                if response.data:
                    df = pd.DataFrame(response.data)
                    
                    st.success(f"✅ Se cargaron {len(df)} registros")
                    
                    # Información de la tabla
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Registros", len(df))
                    with col2:
                        st.metric("Columnas", len(df.columns))
                    with col3:
                        st.metric("Memoria", f"{df.memory_usage(deep=True).sum() / 1024:.2f} KB")
                    
                    # Mostrar datos
                    st.markdown("### 📊 Datos")
                    st.dataframe(df, use_container_width=True, height=400)
                    
                    # Descargar CSV
                    csv = df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Descargar CSV",
                        data=csv,
                        file_name=f"{table_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                    
                    # Información de columnas
                    with st.expander("ℹ️ Información de Columnas"):
                        info_df = pd.DataFrame({
                            'Columna': df.columns,
                            'Tipo': df.dtypes.astype(str),
                            'No Nulos': df.notnull().sum(),
                            'Nulos': df.isnull().sum()
                        })
                        st.dataframe(info_df, use_container_width=True)
                else:
                    st.warning("⚠️ No se encontraron datos")

# ============================================================================
# EJECUCIÓN
# ============================================================================

if __name__ == "__main__":
    main()
