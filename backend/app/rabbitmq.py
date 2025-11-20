import pika
import json
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class RabbitMQProducer:
    def __init__(self):
        self.connection = None
        self.channel = None
        
    def connect(self):
        """Establish connection to RabbitMQ"""
        try:
            parameters = pika.URLParameters(settings.rabbitmq_url)
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            # Declare queue
            self.channel.queue_declare(queue=settings.rabbitmq_queue, durable=True)
            logger.info("Connected to RabbitMQ")
        except Exception as e:
            logger.error(f"Failed to connect to RabbitMQ: {e}")
            raise
    
    def publish_job(self, document_id: int, file_path: str):
        """Publish a PDF processing job to the queue"""
        if not self.channel:
            self.connect()
        
        message = {
            "document_id": document_id,
            "file_path": file_path
        }
        
        try:
            self.channel.basic_publish(
                exchange='',
                routing_key=settings.rabbitmq_queue,
                body=json.dumps(message),
                properties=pika.BasicProperties(
                    delivery_mode=2,  # Make message persistent
                )
            )
            logger.info(f"Published job for document {document_id}")
        except Exception as e:
            logger.error(f"Failed to publish job: {e}")
            raise
    
    def close(self):
        """Close RabbitMQ connection"""
        if self.connection and not self.connection.is_closed:
            self.connection.close()
            logger.info("Closed RabbitMQ connection")


# Global producer instance
rabbitmq_producer = RabbitMQProducer()
