#!/usr/bin/env python3
"""
Script para verificar el total de documentos en MongoDB Atlas
"""

import os
import sys
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

def main():
    try:
        print("🔍 Conectando a MongoDB Atlas...")
        client = MongoClient(
            os.getenv("MONGODB_URI"),
            serverSelectionTimeoutMS=10000
        )
        
        db = client[os.getenv("DB_NAME")]
        collection = db[os.getenv("COLLECTION_NAME")]
        
        # Contar documentos
        total = collection.count_documents({})
        print(f"\n📊 Total de documentos en Data Lake: {total}")
        
        # Verificar en Supabase si tenemos conexión
        try:
            from supabase import create_client
            supabase = create_client(
                os.getenv("SUPABASE_URL"),
                os.getenv("SUPABASE_KEY")
            )
            
            # Contar personas en Supabase
            result = supabase.table('persons').select('id', count='exact').execute()
            supabase_count = result.count
            print(f"📊 Total de personas en Data Warehouse: {supabase_count}")
            print(f"\n📈 Diferencia: {total - supabase_count} documentos por procesar")
            
        except Exception as e:
            print(f"⚠️  No se pudo conectar a Supabase: {e}")
        
        # Mostrar muestra de documento
        print("\n📝 Estructura de documento de muestra:")
        sample = collection.find_one()
        if sample:
            for key in sample.keys():
                if key != '_id':
                    value_type = type(sample[key]).__name__
                    print(f"  - {key}: {value_type}")
        
        client.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
