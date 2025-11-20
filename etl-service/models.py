"""
Modelos de datos para validación y transformación
MongoDB (Data Lake) → Supabase (Data Warehouse)
"""

from typing import Optional
from pydantic import BaseModel, EmailStr, validator
import re


class PersonalData(BaseModel):
    """Modelo para datos personales"""
    name: str
    last_name: str
    sex: Optional[str] = None
    telfnumber: str
    passport: str
    email: EmailStr
    
    @validator('sex')
    def validate_sex(cls, v):
        if v and v not in ['M', 'F', 'ND']:
            return 'ND'
        return v
    
    @validator('passport')
    def validate_passport(cls, v):
        if not v or len(v) < 3:
            raise ValueError("Pasaporte inválido")
        return v.strip().upper()


class Location(BaseModel):
    """Modelo para ubicación"""
    fullname: Optional[str] = None
    city: str
    address: str
    
    @validator('city', 'address')
    def validate_not_empty(cls, v):
        if not v or v.strip() == "":
            raise ValueError("Campo vacío no permitido")
        return v.strip()


class ProfessionalData(BaseModel):
    """Modelo para datos profesionales"""
    fullname: Optional[str] = None
    company: str
    company_address: str
    company_telfnumber: str
    company_email: EmailStr
    job: str
    
    @validator('company', 'job')
    def validate_not_empty(cls, v):
        if not v or v.strip() == "":
            raise ValueError("Campo vacío no permitido")
        return v.strip()


class BankData(BaseModel):
    """Modelo para datos bancarios"""
    passport: str
    IBAN: str
    salary: str
    
    @validator('IBAN')
    def validate_iban(cls, v):
        # Eliminar espacios y convertir a mayúsculas
        iban = v.replace(" ", "").upper()
        if len(iban) < 15:
            raise ValueError("IBAN inválido")
        return iban
    
    @validator('salary')
    def parse_salary(cls, v):
        """Extrae el valor numérico del salario"""
        # Elimina símbolos de moneda y extrae solo números
        numbers = re.findall(r'\d+', v)
        if numbers:
            return numbers[0]
        return "0"


class NetData(BaseModel):
    """Modelo para datos de red"""
    address: str
    IPv4: str
    
    @validator('IPv4')
    def validate_ipv4(cls, v):
        parts = v.split('.')
        if len(parts) != 4:
            raise ValueError("IPv4 inválida")
        for part in parts:
            if not part.isdigit() or not 0 <= int(part) <= 255:
                raise ValueError("IPv4 inválida")
        return v


class MongoDocument(BaseModel):
    """Modelo para documento completo de MongoDB"""
    timestamp: str
    personal_data: PersonalData
    location: Location
    professional_data: ProfessionalData
    bank_data: BankData
    net_data: NetData
    
    def validate_consistency(self) -> tuple[bool, list[str]]:
        """
        Valida la consistencia de los datos entre las diferentes secciones.
        
        Returns:
            tuple: (es_válido, lista_de_errores)
        """
        errors = []
        
        # Verificar que el pasaporte coincida
        if self.personal_data.passport != self.bank_data.passport:
            errors.append(f"Pasaporte inconsistente: {self.personal_data.passport} != {self.bank_data.passport}")
        
        # Verificar que el nombre completo sea consistente (solo si ambos existen)
        if self.location.fullname and self.professional_data.fullname:
            if self.location.fullname != self.professional_data.fullname:
                errors.append(f"Nombre completo inconsistente en location vs professional")
        
        # Verificar que la dirección sea consistente entre location y net_data
        if self.location.address != self.net_data.address:
            errors.append(f"Dirección inconsistente: location != net_data")
        
        return (len(errors) == 0, errors)


class PersonWarehouse(BaseModel):
    """Modelo para tabla persons en Supabase"""
    passport: str
    name: str
    last_name: str
    sex: Optional[str]
    email: str
    phone_number: str


class LocationWarehouse(BaseModel):
    """Modelo para tabla locations en Supabase"""
    city: str
    address: str
    ipv4: str


class CompanyWarehouse(BaseModel):
    """Modelo para tabla companies en Supabase"""
    name: str
    address: str
    phone_number: str
    email: str


class EmploymentWarehouse(BaseModel):
    """Modelo para tabla employments en Supabase"""
    job_title: str


class BankAccountWarehouse(BaseModel):
    """Modelo para tabla bank_accounts en Supabase"""
    iban: str
    salary: float
    currency: str
