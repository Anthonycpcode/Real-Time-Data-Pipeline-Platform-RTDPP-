-- ============================================================================
-- Script SQL para crear el Data Warehouse en Supabase (PostgreSQL)
-- MongoDB Atlas → Supabase ETL Pipeline
-- ============================================================================

-- Eliminar tablas si existen (solo para desarrollo)
DROP TABLE IF EXISTS bank_accounts CASCADE;
DROP TABLE IF EXISTS employments CASCADE;
DROP TABLE IF EXISTS locations CASCADE;
DROP TABLE IF EXISTS companies CASCADE;
DROP TABLE IF EXISTS persons CASCADE;

-- ============================================================================
-- Tabla: persons (Personas)
-- Almacena información personal única identificada por pasaporte
-- ============================================================================
CREATE TABLE persons (
    id SERIAL PRIMARY KEY,
    passport VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    sex CHAR(2) CHECK (sex IN ('M', 'F', 'ND')),
    email VARCHAR(255) NOT NULL,
    phone_number VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Índices para persons
CREATE INDEX idx_persons_passport ON persons(passport);
CREATE INDEX idx_persons_email ON persons(email);
CREATE INDEX idx_persons_name ON persons(name, last_name);

-- ============================================================================
-- Tabla: locations (Ubicaciones)
-- Almacena ubicaciones físicas y virtuales de las personas
-- ============================================================================
CREATE TABLE locations (
    id SERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
    city VARCHAR(100) NOT NULL,
    address TEXT NOT NULL,
    ipv4 VARCHAR(15),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Índices para locations
CREATE INDEX idx_locations_person_id ON locations(person_id);
CREATE INDEX idx_locations_city ON locations(city);
CREATE INDEX idx_locations_ipv4 ON locations(ipv4);

-- ============================================================================
-- Tabla: companies (Compañías)
-- Almacena información de empresas (sin duplicados)
-- ============================================================================
CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) UNIQUE NOT NULL,
    address TEXT,
    phone_number VARCHAR(50),
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Índices para companies
CREATE INDEX idx_companies_name ON companies(name);
CREATE INDEX idx_companies_email ON companies(email);

-- ============================================================================
-- Tabla: employments (Empleos)
-- Relaciona personas con compañías y sus puestos de trabajo
-- ============================================================================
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

-- Índices para employments
CREATE INDEX idx_employments_person_id ON employments(person_id);
CREATE INDEX idx_employments_company_id ON employments(company_id);
CREATE INDEX idx_employments_is_current ON employments(is_current);

-- ============================================================================
-- Tabla: bank_accounts (Cuentas Bancarias)
-- Almacena información bancaria de las personas
-- ============================================================================
CREATE TABLE bank_accounts (
    id SERIAL PRIMARY KEY,
    person_id INTEGER NOT NULL REFERENCES persons(id) ON DELETE CASCADE,
    iban VARCHAR(34) UNIQUE NOT NULL,
    salary DECIMAL(12, 2),
    currency VARCHAR(3) DEFAULT 'EUR',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Índices para bank_accounts
CREATE INDEX idx_bank_accounts_person_id ON bank_accounts(person_id);
CREATE INDEX idx_bank_accounts_iban ON bank_accounts(iban);

-- ============================================================================
-- Triggers para actualizar updated_at automáticamente
-- ============================================================================

-- Función para actualizar timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers
CREATE TRIGGER update_persons_updated_at BEFORE UPDATE ON persons
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_companies_updated_at BEFORE UPDATE ON companies
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_bank_accounts_updated_at BEFORE UPDATE ON bank_accounts
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- Vistas útiles para análisis
-- ============================================================================

-- Vista: Información completa de personas con su último empleo
CREATE OR REPLACE VIEW v_persons_current_job AS
SELECT 
    p.id,
    p.passport,
    p.name,
    p.last_name,
    p.email,
    p.phone_number,
    c.name as company_name,
    e.job_title,
    b.salary,
    b.currency,
    l.city,
    l.address
FROM persons p
LEFT JOIN employments e ON p.id = e.person_id AND e.is_current = TRUE
LEFT JOIN companies c ON e.company_id = c.id
LEFT JOIN bank_accounts b ON p.id = b.person_id
LEFT JOIN locations l ON p.id = l.person_id;

-- Vista: Estadísticas por compañía
CREATE OR REPLACE VIEW v_company_stats AS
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

-- Vista: Distribución geográfica
CREATE OR REPLACE VIEW v_geographic_distribution AS
SELECT 
    l.city,
    COUNT(DISTINCT l.person_id) as total_persons,
    AVG(b.salary) as average_salary
FROM locations l
LEFT JOIN bank_accounts b ON l.person_id = b.person_id
GROUP BY l.city
ORDER BY total_persons DESC;

-- ============================================================================
-- Comentarios en las tablas
-- ============================================================================

COMMENT ON TABLE persons IS 'Tabla principal de personas con datos personales únicos';
COMMENT ON TABLE locations IS 'Ubicaciones físicas y virtuales de las personas';
COMMENT ON TABLE companies IS 'Catálogo de compañías sin duplicados';
COMMENT ON TABLE employments IS 'Relación entre personas y compañías con historial laboral';
COMMENT ON TABLE bank_accounts IS 'Información bancaria y salarios de las personas';

-- ============================================================================
-- Permisos (ajustar según necesidades)
-- ============================================================================

-- Para desarrollo/testing, dar acceso completo
-- En producción, ajustar permisos según roles

-- ============================================================================
-- Datos de prueba (opcional - comentar en producción)
-- ============================================================================

/*
-- Insertar persona de prueba
INSERT INTO persons (passport, name, last_name, sex, email, phone_number)
VALUES ('TEST001', 'Juan', 'Pérez', 'M', 'juan.perez@test.com', '+34600000000');

-- Insertar compañía de prueba
INSERT INTO companies (name, address, phone_number, email)
VALUES ('Tech Corp Test', 'Calle Test 123', '+34900000000', 'info@techcorp.test');
*/

-- ============================================================================
-- Fin del script
-- ============================================================================

SELECT 'Schema creado exitosamente! 🎉' as status;
