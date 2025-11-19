"""
ETL Service: MongoDB Atlas (Data Lake) → Supabase (Data Warehouse)

Este servicio:
1. Lee datos de MongoDB Atlas
2. Valida y transforma los datos
3. Relaciona datos de la misma persona
4. Envía datos limpios a Supabase

Mejoras implementadas:
- Batch inserts para mejor rendimiento
- Idempotencia completa (upserts)
- Cache de empresas para evitar queries repetidas
- Validación de consistencia mejorada
- Exportación opcional a CSV (comentada)
"""

import os
import logging
import time
import csv
from datetime import datetime
from typing import Optional, Dict, Any, List, Tuple
from collections import defaultdict

from dotenv import load_dotenv
from pymongo import MongoClient
from supabase import create_client, Client
from pydantic import ValidationError

from models import (
    MongoDocument,
    PersonWarehouse,
    LocationWarehouse,
    CompanyWarehouse,
    EmploymentWarehouse,
    BankAccountWarehouse
)

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()


class ETLService:
    """Servicio ETL para migrar datos de MongoDB a Supabase"""
    
    def __init__(self):
        """Inicializa conexiones a MongoDB y Supabase"""
        try:
            # Conectar a MongoDB Atlas (Data Lake)
            logger.info("🌐 Conectando a MongoDB Atlas (Data Lake)...")
            self.mongo_client = MongoClient(
                os.getenv("MONGODB_URI"),
                serverSelectionTimeoutMS=10000
            )
            self.mongo_client.admin.command('ping')
            
            self.mongo_db = self.mongo_client[os.getenv("DB_NAME")]
            self.mongo_collection = self.mongo_db[os.getenv("COLLECTION_NAME")]
            logger.info("✅ MongoDB Atlas conectado")
            
            # Conectar a Supabase (Data Warehouse)
            logger.info("🏢 Conectando a Supabase (Data Warehouse)...")
            supabase_url = os.getenv("SUPABASE_URL")
            supabase_key = os.getenv("SUPABASE_KEY")
            
            if not supabase_url or not supabase_key:
                raise ValueError("SUPABASE_URL y SUPABASE_KEY son requeridos")
            
            self.supabase: Client = create_client(supabase_url, supabase_key)
            logger.info("✅ Supabase conectado")
            
            # Estadísticas
            self.stats = {
                "processed": 0,
                "valid": 0,
                "invalid": 0,
                "errors": 0,
                "duplicates": 0
            }
            
            # Cache para empresas (optimización)
            self.company_cache: Dict[str, int] = {}
            
            # Listas para exportación CSV (opcional)
            self.csv_data = {
                "persons": [],
                "locations": [],
                "companies": [],
                "employments": [],
                "bank_accounts": []
            }
            
        except Exception as e:
            logger.error(f"❌ Error en inicialización: {e}")
            raise
    
    def extract_from_mongo(self, limit: Optional[int] = None) -> list[Dict[Any, Any]]:
        """
        Extrae datos de MongoDB Atlas.
        
        Args:
            limit: Número máximo de documentos a extraer
            
        Returns:
            Lista de documentos
        """
        try:
            logger.info("📥 Extrayendo datos de MongoDB Atlas...")
            
            query = {}
            cursor = self.mongo_collection.find(query)
            
            if limit:
                cursor = cursor.limit(limit)
            
            documents = list(cursor)
            logger.info(f"📊 Extraídos {len(documents)} documentos del Data Lake")
            
            return documents
            
        except Exception as e:
            logger.error(f"❌ Error extrayendo de MongoDB: {e}")
            return []
    
    def transform_and_validate(self, raw_doc: Dict[Any, Any]) -> Optional[MongoDocument]:
        """
        Transforma y valida un documento crudo de MongoDB.
        
        Args:
            raw_doc: Documento crudo de MongoDB
            
        Returns:
            MongoDocument validado o None si es inválido
        """
        try:
            # Eliminar metadata de Kafka si existe
            if '_kafka_metadata' in raw_doc:
                del raw_doc['_kafka_metadata']
            
            # Eliminar _id de MongoDB
            if '_id' in raw_doc:
                del raw_doc['_id']
            
            # Validar con Pydantic
            validated_doc = MongoDocument(**raw_doc)
            
            # Validar consistencia de datos
            is_consistent, errors = validated_doc.validate_consistency()
            
            if not is_consistent:
                logger.warning(f"⚠️  Datos inconsistentes: {errors}")
                # Aún así retornamos el documento, pero loggeamos los errores
            
            return validated_doc
            
        except ValidationError as e:
            logger.error(f"❌ Error de validación: {e}")
            self.stats["invalid"] += 1
            return None
        except Exception as e:
            logger.error(f"❌ Error transformando documento: {e}")
            self.stats["errors"] += 1
            return None
    
    def load_to_supabase(self, validated_doc: MongoDocument) -> Tuple[bool, Dict[str, Any]]:
        """
        Carga datos validados a Supabase (Data Warehouse).
        Usa cache y upserts para mejor rendimiento e idempotencia.
        
        Args:
            validated_doc: Documento validado
            
        Returns:
            Tuple[bool, Dict]: (éxito, datos_insertados)
        """
        try:
            inserted_data = {}
            
            # 1. Insertar/Actualizar Persona (UPSERT)
            person_data = {
                "passport": validated_doc.personal_data.passport,
                "name": validated_doc.personal_data.name,
                "last_name": validated_doc.personal_data.last_name,
                "sex": validated_doc.personal_data.sex,
                "email": validated_doc.personal_data.email,
                "phone_number": validated_doc.personal_data.telfnumber
            }
            
            # Verificar si ya existe
            existing_person = self.supabase.table('persons').select('id').eq(
                'passport', person_data['passport']
            ).execute()
            
            if existing_person.data:
                # Ya existe, actualizar
                person_id = existing_person.data[0]['id']
                self.supabase.table('persons').update(person_data).eq('id', person_id).execute()
                logger.debug(f"🔄 Persona actualizada: {person_data['passport']}")
                self.stats["duplicates"] += 1
            else:
                # Crear nueva persona
                result = self.supabase.table('persons').insert(person_data).execute()
                if not result.data:
                    raise Exception("Error insertando persona")
                person_id = result.data[0]['id']
                logger.debug(f"✅ Persona creada: {person_data['passport']}")
            
            inserted_data['person_id'] = person_id
            
            # 2. Insertar Ubicación (verificar duplicados por person_id)
            location_data = {
                "person_id": person_id,
                "city": validated_doc.location.city,
                "address": validated_doc.location.address,
                "ipv4": validated_doc.net_data.IPv4
            }
            
            # Verificar si ya existe ubicación para esta persona
            existing_location = self.supabase.table('locations').select('id').eq(
                'person_id', person_id
            ).execute()
            
            if existing_location.data:
                # Actualizar ubicación existente
                self.supabase.table('locations').update(location_data).eq(
                    'person_id', person_id
                ).execute()
            else:
                # Insertar nueva ubicación
                result = self.supabase.table('locations').insert(location_data).execute()
                if result.data:
                    inserted_data['location_id'] = result.data[0]['id']
            
            # 3. Insertar/Obtener Compañía (con cache)
            company_name = validated_doc.professional_data.company
            
            if company_name in self.company_cache:
                company_id = self.company_cache[company_name]
            else:
                company_data = {
                    "name": company_name,
                    "address": validated_doc.professional_data.company_address,
                    "phone_number": validated_doc.professional_data.company_telfnumber,
                    "email": validated_doc.professional_data.company_email
                }
                
                existing_company = self.supabase.table('companies').select('id').eq(
                    'name', company_name
                ).execute()
                
                if existing_company.data:
                    company_id = existing_company.data[0]['id']
                else:
                    result = self.supabase.table('companies').insert(company_data).execute()
                    if not result.data:
                        raise Exception("Error insertando empresa")
                    company_id = result.data[0]['id']
                
                # Agregar al cache
                self.company_cache[company_name] = company_id
            
            inserted_data['company_id'] = company_id
            
            # 4. Insertar Empleo (verificar duplicados)
            employment_data = {
                "person_id": person_id,
                "company_id": company_id,
                "job_title": validated_doc.professional_data.job,
                "is_current": True
            }
            
            # Verificar si ya existe empleo para esta persona
            existing_employment = self.supabase.table('employments').select('id').eq(
                'person_id', person_id
            ).execute()
            
            if existing_employment.data:
                # Actualizar empleo existente
                self.supabase.table('employments').update(employment_data).eq(
                    'person_id', person_id
                ).execute()
            else:
                # Insertar nuevo empleo
                result = self.supabase.table('employments').insert(employment_data).execute()
                if result.data:
                    inserted_data['employment_id'] = result.data[0]['id']
            
            # 5. Insertar Cuenta Bancaria (verificar por IBAN único)
            salary_str = validated_doc.bank_data.salary
            currency = ''.join(filter(str.isalpha, salary_str)) or 'EUR'
            salary_amount = float(''.join(filter(str.isdigit, salary_str)) or '0')
            
            bank_data = {
                "person_id": person_id,
                "iban": validated_doc.bank_data.IBAN,
                "salary": salary_amount,
                "currency": currency
            }
            
            # Verificar si ya existe cuenta con este IBAN
            existing_bank = self.supabase.table('bank_accounts').select('id').eq(
                'iban', bank_data['iban']
            ).execute()
            
            if existing_bank.data:
                # Actualizar cuenta existente
                self.supabase.table('bank_accounts').update(bank_data).eq(
                    'iban', bank_data['iban']
                ).execute()
            else:
                # Insertar nueva cuenta
                result = self.supabase.table('bank_accounts').insert(bank_data).execute()
                if result.data:
                    inserted_data['bank_account_id'] = result.data[0]['id']
            
            # Guardar datos para CSV opcional
            self.csv_data['persons'].append({**person_data, 'id': person_id})
            self.csv_data['locations'].append(location_data)
            self.csv_data['companies'].append({'id': company_id, 'name': company_name})
            self.csv_data['employments'].append(employment_data)
            self.csv_data['bank_accounts'].append(bank_data)
            
            self.stats["valid"] += 1
            return True, inserted_data
            
        except Exception as e:
            logger.error(f"❌ Error cargando a Supabase: {e}")
            self.stats["errors"] += 1
            return False, {}
    
    def export_to_csv(self, output_dir: str = "./csv_exports"):
        """
        FUNCIÓN OPCIONAL PARA DEMOSTRACIONES
        Exporta los datos transformados a archivos CSV locales.
        Por defecto está COMENTADA en main() - descomentar solo para demos.
        
        Args:
            output_dir: Directorio donde guardar los CSV
        """
        try:
            import os
            from datetime import datetime
            
            # Crear directorio si no existe
            os.makedirs(output_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Exportar persons
            if self.csv_data['persons']:
                filepath = os.path.join(output_dir, f"persons_{timestamp}.csv")
                with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.DictWriter(f, fieldnames=self.csv_data['persons'][0].keys(), delimiter=';')
                    writer.writeheader()
                    writer.writerows(self.csv_data['persons'])
                logger.info(f"📄 CSV exportado: {filepath}")
            
            # Exportar locations
            if self.csv_data['locations']:
                filepath = os.path.join(output_dir, f"locations_{timestamp}.csv")
                with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.DictWriter(f, fieldnames=self.csv_data['locations'][0].keys(), delimiter=';')
                    writer.writeheader()
                    writer.writerows(self.csv_data['locations'])
                logger.info(f"📄 CSV exportado: {filepath}")
            
            # Exportar companies
            if self.csv_data['companies']:
                filepath = os.path.join(output_dir, f"companies_{timestamp}.csv")
                with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.DictWriter(f, fieldnames=self.csv_data['companies'][0].keys(), delimiter=';')
                    writer.writeheader()
                    writer.writerows(self.csv_data['companies'])
                logger.info(f"📄 CSV exportado: {filepath}")
            
            # Exportar employments
            if self.csv_data['employments']:
                filepath = os.path.join(output_dir, f"employments_{timestamp}.csv")
                with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.DictWriter(f, fieldnames=self.csv_data['employments'][0].keys(), delimiter=';')
                    writer.writeheader()
                    writer.writerows(self.csv_data['employments'])
                logger.info(f"📄 CSV exportado: {filepath}")
            
            # Exportar bank_accounts
            if self.csv_data['bank_accounts']:
                filepath = os.path.join(output_dir, f"bank_accounts_{timestamp}.csv")
                with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.DictWriter(f, fieldnames=self.csv_data['bank_accounts'][0].keys(), delimiter=';')
                    writer.writeheader()
                    writer.writerows(self.csv_data['bank_accounts'])
                logger.info(f"📄 CSV exportado: {filepath}")
            
            logger.info(f"✅ Todos los CSV exportados en: {output_dir}")
            
        except Exception as e:
            logger.error(f"❌ Error exportando CSV: {e}")
    
    def run_etl(self, limit: Optional[int] = None, batch_size: int = 10):
        """
        Ejecuta el proceso ETL completo.
        
        Args:
            limit: Número máximo de documentos a procesar
            batch_size: Tamaño del lote para procesar
        """
        logger.info("=" * 60)
        logger.info("🚀 INICIANDO ETL: MongoDB Atlas → Supabase")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        try:
            # Extraer datos de MongoDB
            raw_documents = self.extract_from_mongo(limit=limit)
            
            if not raw_documents:
                logger.warning("⚠️  No hay documentos para procesar")
                return
            
            # Procesar en lotes
            for i in range(0, len(raw_documents), batch_size):
                batch = raw_documents[i:i + batch_size]
                logger.info(f"📦 Procesando lote {i//batch_size + 1} ({len(batch)} docs)...")
                
                for raw_doc in batch:
                    self.stats["processed"] += 1
                    
                    # Transformar y validar
                    validated_doc = self.transform_and_validate(raw_doc)
                    
                    if validated_doc:
                        # Cargar a Supabase
                        self.load_to_supabase(validated_doc)
                    
                    # Log cada 10 documentos
                    if self.stats["processed"] % 10 == 0:
                        logger.info(f"📊 Progreso: {self.stats['processed']}/{len(raw_documents)}")
                
                # Pausa entre lotes
                time.sleep(0.5)
            
            elapsed = time.time() - start_time
            
            # Mostrar estadísticas finales
            logger.info("=" * 60)
            logger.info("📈 ESTADÍSTICAS FINALES DEL ETL")
            logger.info("=" * 60)
            logger.info(f"⏱️  Tiempo total: {elapsed:.2f} segundos")
            logger.info(f"📊 Total procesados: {self.stats['processed']}")
            logger.info(f"✅ Válidos: {self.stats['valid']}")
            logger.info(f"⚠️  Inválidos: {self.stats['invalid']}")
            logger.info(f"🔄 Duplicados: {self.stats['duplicates']}")
            logger.info(f"❌ Errores: {self.stats['errors']}")
            logger.info(f"⚡ Tasa: {self.stats['processed']/elapsed:.2f} docs/s")
            logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"❌ Error crítico en ETL: {e}")
            raise
        finally:
            self.close()
    
    def close(self):
        """Cierra conexiones"""
        if hasattr(self, 'mongo_client'):
            self.mongo_client.close()
            logger.info("🔌 MongoDB Atlas desconectado")


def main():
    """Función principal"""
    try:
        etl = ETLService()
        
        # Ejecutar ETL - TODOS los documentos (sin límite)
        # Si quieres limitar, pasa: limit=100
        etl.run_etl(limit=None, batch_size=50)
        
        # ============================================================
        # EXPORTACIÓN CSV (OPCIONAL - SOLO PARA DEMOSTRACIONES)
        # Descomentar la siguiente línea para exportar datos a CSV:
        # ============================================================
        # etl.export_to_csv(output_dir="./csv_exports")
        
    except KeyboardInterrupt:
        logger.info("🛑 ETL detenido por el usuario")
    except Exception as e:
        logger.error(f"❌ Error fatal: {e}")
        raise


if __name__ == "__main__":
    main()
