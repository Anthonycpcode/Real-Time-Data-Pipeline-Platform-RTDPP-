"""
Kafka to MongoDB Atlas consumer module.
Compatible con kafka-python-ng 2.2.2
"""

import json
import logging
import os
import sys
import time
from datetime import datetime

from kafka import KafkaConsumer
from kafka.errors import KafkaError
from pymongo import MongoClient
from pymongo.errors import PyMongoError, ServerSelectionTimeoutError

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


class KafkaMongoConsumer:
    """Consumer que lee de Kafka y escribe a MongoDB Atlas."""

    def __init__(self):
        """Inicializa conexiones a MongoDB Atlas y Kafka."""
        self.mongo_client = None
        self.consumer = None

        try:
            # Verificar variables de entorno
            self._verify_env_vars()

            # Conectar a MongoDB Atlas
            self._connect_mongodb()

            # Conectar a Kafka
            self._connect_kafka()

        except Exception as e:
            logger.error("❌ Error en inicialización: %s", str(e))
            self.close()
            raise

    def _verify_env_vars(self):
        """Verifica que todas las variables de entorno necesarias estén configuradas."""
        required_vars = ["MONGODB_URI", "DB_NAME", "COLLECTION_NAME", "KAFKA_TOPIC"]
        missing = [var for var in required_vars if not os.getenv(var)]

        if missing:
            raise ValueError(f"Variables de entorno faltantes: {', '.join(missing)}")

        logger.info("✅ Variables de entorno verificadas")

    def _connect_mongodb(self):
        """Conecta a MongoDB Atlas."""
        mongo_uri = os.getenv("MONGODB_URI")

        logger.info("🌐 Conectando a MongoDB Atlas...")

        self.mongo_client = MongoClient(
            mongo_uri,
            serverSelectionTimeoutMS=15000,
            connectTimeoutMS=15000,
            socketTimeoutMS=15000,
            maxPoolSize=10,
            retryWrites=True,
        )

        # Verificar conexión
        self.mongo_client.admin.command("ping")
        logger.info("✅ MongoDB Atlas conectado exitosamente")

        # Configurar base de datos y colección
        db_name = os.getenv("DB_NAME")
        collection_name = os.getenv("COLLECTION_NAME")

        self.db = self.mongo_client[db_name]
        self.collection = self.db[collection_name]

        # Mostrar estadísticas iniciales
        doc_count = self.collection.count_documents({})
        logger.info("📊 Base de datos: %s", db_name)
        logger.info("📊 Colección: %s", collection_name)
        logger.info("📊 Documentos existentes: %d", doc_count)

    def _connect_kafka(self):
        """Conecta al consumer de Kafka."""
        kafka_servers = os.getenv("KAFKA_SERVERS", "kafka:9092")
        kafka_topic = os.getenv("KAFKA_TOPIC")
        kafka_group = os.getenv("KAFKA_CONSUMER_GROUP", "mongo-consumer-group")

        logger.info("📡 Configurando Kafka Consumer...")
        logger.info("📡 Servers: %s", kafka_servers)
        logger.info("📡 Topic: %s", kafka_topic)
        logger.info("📡 Group ID: %s", kafka_group)

        self.consumer = KafkaConsumer(
            kafka_topic,
            bootstrap_servers=kafka_servers.split(","),
            value_deserializer=self._deserialize_message,
            auto_offset_reset="earliest",  # Leer desde el principio
            enable_auto_commit=True,
            auto_commit_interval_ms=1000,
            group_id=kafka_group,
            max_poll_records=10,
            session_timeout_ms=30000,
            heartbeat_interval_ms=10000,
            consumer_timeout_ms=60000,  # 60 segundos timeout
        )

        logger.info("✅ Kafka Consumer configurado exitosamente")

        # Verificar particiones asignadas
        partitions = self.consumer.assignment()
        logger.info("📊 Particiones asignadas: %s", partitions)

    def _deserialize_message(self, message_bytes):
        """
        Deserializa el mensaje de Kafka.

        Args:
            message_bytes: Bytes del mensaje

        Returns:
            dict: Mensaje deserializado o None si hay error
        """
        try:
            return json.loads(message_bytes.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            logger.error("❌ Error deserializando mensaje: %s", str(e))
            return None

    def consume_and_store(self):
        """Consume mensajes de Kafka y los almacena en MongoDB Atlas."""
        logger.info("🚀 Iniciando consumo de mensajes...")
        logger.info("⏳ Esperando mensajes de Kafka...")

        message_count = 0
        error_count = 0
        start_time = time.time()

        try:
            for message in self.consumer:
                try:
                    # Validar mensaje
                    if message.value is None:
                        logger.warning("⚠️ Mensaje vacío recibido, ignorando...")
                        continue

                    data = message.value
                    message_count += 1

                    # Validar que sea un diccionario
                    if not isinstance(data, dict):
                        logger.warning("⚠️ Mensaje no es dict: %s", type(data))
                        error_count += 1
                        continue

                    # Añadir metadata de Kafka
                    enriched_data = {
                        **data,
                        "_kafka_metadata": {
                            "topic": message.topic,
                            "partition": message.partition,
                            "offset": message.offset,
                            "timestamp": message.timestamp,
                            "timestamp_type": message.timestamp_type,
                            "consumed_at": datetime.utcnow().isoformat(),
                        },
                    }

                    # Insertar en MongoDB Atlas
                    result = self.collection.insert_one(enriched_data)

                    logger.info(
                        "✅ [%d] Mensaje procesado → MongoDB | "
                        "Offset: %d | ID: %s | Keys: %s",
                        message_count,
                        message.offset,
                        str(result.inserted_id)[:12],
                        list(data.keys())[:5],
                    )

                    # Estadísticas cada 10 mensajes
                    if message_count % 10 == 0:
                        elapsed = time.time() - start_time
                        rate = message_count / elapsed if elapsed > 0 else 0
                        logger.info(
                            "📊 Estadísticas | Total: %d | Errores: %d | "
                            "Tasa: %.2f msg/s",
                            message_count,
                            error_count,
                            rate,
                        )

                except PyMongoError as e:
                    logger.error("❌ Error MongoDB: %s", str(e))
                    error_count += 1

                except Exception as e:
                    logger.error("❌ Error procesando mensaje: %s", str(e))
                    error_count += 1

        except KeyboardInterrupt:
            logger.info("🛑 Detenido por usuario")

        except KafkaError as e:
            logger.error("❌ Error Kafka: %s", str(e))

        finally:
            elapsed = time.time() - start_time
            logger.info("=" * 60)
            logger.info("📈 Resumen Final:")
            logger.info("   Total procesados: %d", message_count)
            logger.info("   Errores: %d", error_count)
            logger.info("   Tiempo total: %.2f segundos", elapsed)
            if message_count > 0:
                logger.info("   Tasa promedio: %.2f msg/s", message_count / elapsed)
            logger.info("=" * 60)
            self.close()

    def close(self):
        """Cierra conexiones de forma limpia."""
        logger.info("🔌 Cerrando conexiones...")

        if self.consumer:
            try:
                self.consumer.close()
                logger.info("✅ Consumer Kafka cerrado")
            except Exception as e:
                logger.error("❌ Error cerrando Kafka: %s", str(e))

        if self.mongo_client:
            try:
                self.mongo_client.close()
                logger.info("✅ Cliente MongoDB cerrado")
            except Exception as e:
                logger.error("❌ Error cerrando MongoDB: %s", str(e))


def main():
    """Función principal."""
    logger.info("=" * 60)
    logger.info("🚀 KAFKA → MONGODB ATLAS CONSUMER")
    logger.info("=" * 60)

    try:
        consumer = KafkaMongoConsumer()
        consumer.consume_and_store()
    except Exception as e:
        logger.error("❌ Error fatal: %s", str(e))
        sys.exit(1)


if __name__ == "__main__":
    main()
