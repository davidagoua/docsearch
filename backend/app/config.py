from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql://docsearch:docsearch123@localhost:5432/docsearch"
    
    # RabbitMQ
    rabbitmq_url: str = "amqp://guest:guest@localhost:5672/"
    rabbitmq_queue: str = "pdf_processing"
    
    # Meilisearch
    meilisearch_url: str = "http://localhost:7700"
    meilisearch_key: str = "masterKey123456"
    meilisearch_index: str = "documents"
    
    # Application
    secret_key: str = "your-secret-key-change-in-production"
    upload_dir: str = "/app/storage"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
